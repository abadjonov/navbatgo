"""Telegram bog‘lash, T1–T3 xabarnomalar, xatoga chidamlilik, T4 eslatma va `messages.py` testlari."""

import asyncio
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Self

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import Settings, normalize_postgres_url, settings
from app.core.security import hash_password
from app.core.time import get_timezone, get_utc_now
from app.jobs.send_reminders import send_due_reminders
from app.models import (
    Appointment,
    AppointmentStatus,
    Service,
    ServiceProvider,
    SlotStatus,
    TimeSlot,
    User,
    UserRole,
)
from app.notifications import telegram as telegram_notifications
from app.notifications.messages import (
    format_appointment_cancelled,
    format_appointment_confirmed,
    format_appointment_reminder,
    format_new_appointment,
)
from bot import api_client as bot_api_client

# conftest.py dagi autouse fixture almashtirishidan oldin asl Telegram funksiyalarini saqlab qolamiz.
_REAL_SEND_MESSAGE = telegram_notifications.send_message
_REAL_SET_TELEGRAM_WEBHOOK = telegram_notifications.set_telegram_webhook


def test_telegram_error_does_not_fail_booking(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_user: User,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Telegram API ulanish xatosi navbat band qilish (`201`) amalini buzmaydi (§15.4, §19)."""
    provider_user.telegram_chat_id = 777001
    db.commit()

    # Haqiqiy send_message’ni ishga tushiramiz, lekin httpx.post tarmoq xatosi tashlasin
    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "test-fake-token")

    def failing_httpx_post(*args: object, **kwargs: object) -> None:
        raise httpx.ConnectError("Telegram API unreachable")

    monkeypatch.setattr(httpx, "post", failing_httpx_post)
    monkeypatch.setattr(telegram_notifications, "send_message", _REAL_SEND_MESSAGE)

    resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert resp.status_code == 201
    appointment_id = resp.json()["id"]

    db.expire_all()
    saved = db.get(Appointment, appointment_id)
    assert saved is not None
    assert saved.status == AppointmentStatus.PENDING


def test_send_message_handles_httpx_error_and_missing_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Asl `send_message` bo‘sh token, tarmoq xatosi va `200 OK` holatlarini to‘g‘ri boshqaradi."""
    # 1) Token bo‘sh bo‘lsa HTTP chaqirmaydi va False qaytaradi
    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "")
    assert _REAL_SEND_MESSAGE(123456, "Salom") is False

    # 2) Tarmoq xatosida exception tashlamaydi va False qaytaradi
    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "test-fake-token")

    def failing_post(*args: object, **kwargs: object) -> None:
        raise httpx.ConnectError("Network down")

    monkeypatch.setattr(httpx, "post", failing_post)
    assert _REAL_SEND_MESSAGE(123456, "Salom") is False

    # 3) Muvaffaqiyatli 200 OK javobda True qaytaradi
    class OkResponse:
        def raise_for_status(self) -> None:
            return None

    monkeypatch.setattr(httpx, "post", lambda *args, **kwargs: OkResponse())
    assert _REAL_SEND_MESSAGE(123456, "Salom") is True


def test_telegram_confirm_invalid_secret_returns_401_or_403(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_user: User,
    auth_headers: Callable[[User], dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Noto‘g‘ri yoki yo‘q `X-Bot-Secret` `403`, to‘g‘ri secret hisobni bog‘lab tokenni o‘chiradi."""
    monkeypatch.setattr(settings, "BOT_API_SECRET", "super-secret-bot-key")
    monkeypatch.setattr(settings, "TELEGRAM_BOT_USERNAME", "NavbatGoBot")

    # Tokensiz /telegram/link -> 401
    assert client.post("/api/v1/telegram/link").status_code == 401

    link_resp = client.post("/api/v1/telegram/link", headers=auth_headers(client_user))
    assert link_resp.status_code == 200
    link_url = link_resp.json()["link"]
    assert link_url.startswith("https://t.me/NavbatGoBot?start=")
    token = link_url.split("?start=", 1)[1]

    # Header yo‘q -> 403
    no_secret = client.post(
        "/api/v1/telegram/confirm",
        json={"token": token, "chat_id": 123456789},
    )
    assert no_secret.status_code in (401, 403)

    # Noto‘g‘ri secret -> 403
    wrong_secret = client.post(
        "/api/v1/telegram/confirm",
        headers={"X-Bot-Secret": "wrong-secret"},
        json={"token": token, "chat_id": 123456789},
    )
    assert wrong_secret.status_code in (401, 403)

    # To‘g‘ri secret -> 200, telegram_linked=True, token o‘chirilgan
    ok_resp = client.post(
        "/api/v1/telegram/confirm",
        headers={"X-Bot-Secret": "super-secret-bot-key"},
        json={"token": token, "chat_id": 123456789},
    )
    assert ok_resp.status_code == 200
    assert ok_resp.json() == {"status": "ok"}

    me_resp = client.get("/api/v1/auth/me", headers=auth_headers(client_user))
    assert me_resp.json()["telegram_linked"] is True

    # Qayta ishlatilgan token -> 404
    reuse_resp = client.post(
        "/api/v1/telegram/confirm",
        headers={"X-Bot-Secret": "super-secret-bot-key"},
        json={"token": token, "chat_id": 123456789},
    )
    assert reuse_resp.status_code == 404

    # Bir xil chat_id boshqa foydalanuvchiga bog‘lansa -> 409
    p_token = (
        client.post("/api/v1/telegram/link", headers=auth_headers(provider_user))
        .json()["link"]
        .split("?start=", 1)[1]
    )
    dup_chat = client.post(
        "/api/v1/telegram/confirm",
        headers={"X-Bot-Secret": "super-secret-bot-key"},
        json={"token": p_token, "chat_id": 123456789},
    )
    assert dup_chat.status_code == 409


def test_reminders_sent_only_for_confirmed_and_only_once(
    db: Session,
    client_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Eslatma (T4) faqat `confirmed` va oraliqdagi navbatlarga hamda faqat 1 marta yuboriladi (§15.5, §19)."""
    monkeypatch.setattr(settings, "REMINDER_MINUTES_BEFORE", 120)

    client_user.telegram_chat_id = 555001
    other_client = User(
        email="client_rem@example.com",
        hashed_password=hash_password("ClientRem123!"),
        full_name="Temur",
        phone_number="+998904445566",
        role=UserRole.CLIENT,
        telegram_chat_id=555002,
    )
    db.add(other_client)
    db.commit()
    db.refresh(other_client)

    now = get_utc_now()

    # 1) confirmed + 60 daqiqadan keyin -> YUBORILISHI KERAK
    slot_due = TimeSlot(
        provider_id=provider_profile.id,
        start_at=now + timedelta(minutes=60),
        end_at=now + timedelta(minutes=90),
        status=SlotStatus.BOOKED,
    )
    # 2) pending + 60 daqiqadan keyin -> YUBORILMASIN
    slot_pending = TimeSlot(
        provider_id=provider_profile.id,
        start_at=now + timedelta(minutes=65),
        end_at=now + timedelta(minutes=95),
        status=SlotStatus.BOOKED,
    )
    # 3) cancelled + 60 daqiqadan keyin -> YUBORILMASIN
    slot_cancelled = TimeSlot(
        provider_id=provider_profile.id,
        start_at=now + timedelta(minutes=70),
        end_at=now + timedelta(minutes=100),
        status=SlotStatus.AVAILABLE,
    )
    # 4) confirmed + 5 soatdan keyin (oraliqdan tashqari) -> YUBORILMASIN
    slot_far = TimeSlot(
        provider_id=provider_profile.id,
        start_at=now + timedelta(hours=5),
        end_at=now + timedelta(hours=5, minutes=30),
        status=SlotStatus.BOOKED,
    )
    db.add_all([slot_due, slot_pending, slot_cancelled, slot_far])
    db.commit()

    appt_due = Appointment(
        client_id=client_user.id,
        provider_id=provider_profile.id,
        service_id=service.id,
        time_slot_id=slot_due.id,
        service_name=service.name,
        price=service.price,
        status=AppointmentStatus.CONFIRMED,
        reminder_sent=False,
    )
    appt_pending = Appointment(
        client_id=other_client.id,
        provider_id=provider_profile.id,
        service_id=service.id,
        time_slot_id=slot_pending.id,
        service_name=service.name,
        price=service.price,
        status=AppointmentStatus.PENDING,
        reminder_sent=False,
    )
    appt_cancelled = Appointment(
        client_id=other_client.id,
        provider_id=provider_profile.id,
        service_id=service.id,
        time_slot_id=slot_cancelled.id,
        service_name=service.name,
        price=service.price,
        status=AppointmentStatus.CANCELLED,
        reminder_sent=False,
    )
    appt_far = Appointment(
        client_id=other_client.id,
        provider_id=provider_profile.id,
        service_id=service.id,
        time_slot_id=slot_far.id,
        service_name=service.name,
        price=service.price,
        status=AppointmentStatus.CONFIRMED,
        reminder_sent=False,
    )
    db.add_all([appt_due, appt_pending, appt_cancelled, appt_far])
    db.commit()

    sent_messages: list[tuple[int, str]] = []
    monkeypatch.setattr(
        telegram_notifications,
        "send_message",
        lambda chat_id, text: (sent_messages.append((chat_id, text)), True)[1],
    )

    first_run = send_due_reminders(db)
    assert first_run == 1
    assert len(sent_messages) == 1
    assert sent_messages[0][0] == 555001
    assert "⏰ Eslatma!" in sent_messages[0][1]
    assert provider_profile.business_name in sent_messages[0][1]

    db.refresh(appt_due)
    db.refresh(appt_pending)
    db.refresh(appt_far)
    assert appt_due.reminder_sent is True
    assert appt_pending.reminder_sent is False
    assert appt_far.reminder_sent is False

    # 2-marta chaqirilganda takroriy eslatma yuborilmaydi
    second_run = send_due_reminders(db)
    assert second_run == 0
    assert len(sent_messages) == 1


def test_t1_t2_t3_background_tasks_deliver_to_correct_recipients(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """T1 provider’ga, T2 mijozga, T3 esa bekor qiluvchining qarshi tomoniga yuboriladi."""
    client_user.telegram_chat_id = 10001
    provider_user.telegram_chat_id = 20002
    db.commit()

    sent: list[tuple[int, str]] = []
    monkeypatch.setattr(
        telegram_notifications,
        "send_message",
        lambda chat_id, text: (sent.append((chat_id, text)), True)[1],
    )

    c_headers = auth_headers(client_user)
    p_headers = auth_headers(provider_user)

    # T1: band qilish -> provider (20002)
    booked = client.post(
        "/api/v1/appointments",
        headers=c_headers,
        json={"service_id": service.id, "time_slot_id": available_slot.id, "note": "Tezroq"},
    )
    assert booked.status_code == 201
    appt_id = booked.json()["id"]
    assert len(sent) == 1
    assert sent[0][0] == 20002
    assert "🆕 Yangi navbat" in sent[0][1]
    assert "80 000 so‘m" in sent[0][1]

    # T2: tasdiqlash -> mijoz (10001)
    assert client.post(f"/api/v1/provider/appointments/{appt_id}/confirm", headers=p_headers).status_code == 200
    assert len(sent) == 2
    assert sent[1][0] == 10001
    assert "✅ Navbatingiz tasdiqlandi!" in sent[1][1]

    # T3 (mijoz bekor qilsa -> provider 20002)
    assert (
        client.post(
            f"/api/v1/appointments/{appt_id}/cancel",
            headers=c_headers,
            json={"reason": "Vaqtim bo‘lmadi"},
        ).status_code
        == 200
    )
    assert len(sent) == 3
    assert sent[2][0] == 20002
    assert "❌ Navbat bekor qilindi" in sent[2][1]
    assert "Vaqtim bo‘lmadi" in sent[2][1]

    # Qayta band qilib provider bekor qiladi -> T3 mijozga (10001)
    rebooked = client.post(
        "/api/v1/appointments",
        headers=c_headers,
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    ).json()
    assert (
        client.post(
            f"/api/v1/provider/appointments/{rebooked['id']}/cancel",
            headers=p_headers,
            json={"reason": "Kasal bo‘lib qoldim"},
        ).status_code
        == 200
    )
    assert sent[-1][0] == 10001
    assert "Kasal bo‘lib qoldim" in sent[-1][1]


def test_message_templates_format_t1_t2_t3_t4() -> None:
    """`messages.py` T1–T4 matnlari Toshkent vaqti (+05:00), o‘zbekcha oy va narx bilan to‘g‘ri chiqadi."""
    # 2026-12-07 05:30 UTC == 2026-12-07 10:30 Asia/Tashkent
    start_utc = datetime(2026, 12, 7, 5, 30, tzinfo=UTC)
    end_utc = datetime(2026, 12, 7, 6, 0, tzinfo=UTC)

    t1_with_note = format_new_appointment(
        client_name="Aziz Karimov",
        client_phone="+998901234567",
        service_name="Soch olish",
        price=80000,
        start_at=start_utc,
        end_at=end_utc,
        note="Soqolni ham to‘g‘rilab bersangiz",
    )
    assert "80 000 so‘m" in t1_with_note
    assert "7-dekabr, 10:30–11:00" in t1_with_note
    assert '📝 "Soqolni ham to‘g‘rilab bersangiz"' in t1_with_note

    t1_no_note = format_new_appointment(
        client_name="Aziz Karimov",
        client_phone="+998901234567",
        service_name="Soch olish",
        price=80000,
        start_at=start_utc,
        end_at=end_utc,
        note=None,
    )
    assert "📝" not in t1_no_note

    t2 = format_appointment_confirmed(
        business_name="Barber Aziz",
        service_name="Soch olish",
        price=80000,
        start_at=start_utc,
        address="Toshkent, Chilonzor 9-kvartal, 12-uy",
        provider_phone="+998901112233",
    )
    assert "✅ Navbatingiz tasdiqlandi!" in t2
    assert "7-dekabr, 10:30" in t2
    assert "📍 Toshkent, Chilonzor 9-kvartal, 12-uy" in t2

    t3_no_reason = format_appointment_cancelled(
        cancelled_by="client",
        business_name="Barber Aziz",
        client_name="Aziz Karimov",
        client_phone="+998901234567",
        start_at=start_utc,
        cancel_reason=None,
    )
    assert "👤 Aziz Karimov (+998901234567)" in t3_no_reason
    assert "💬 Sabab:" not in t3_no_reason

    tz = get_timezone()
    same_day_ref = datetime(2026, 12, 7, 8, 30, tzinfo=tz)
    t4_today = format_appointment_reminder(
        business_name="Barber Aziz",
        service_name="Soch olish",
        start_at=start_utc,
        address="Toshkent, Chilonzor 9-kvartal, 12-uy",
        minutes_before=120,
        reference_now=same_day_ref,
    )
    assert "2 soatdan keyin uchrashuvingiz bor:" in t4_today
    assert "🗓 Bugun, 10:30" in t4_today


def test_bot_api_client_confirm_handles_success_and_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`bot/api_client.py` `200`, `404` va tarmoq xatolarini xavfsiz qaytaradi."""

    class FakeResponse:
        def __init__(self, status_code: int) -> None:
            self.status_code = status_code

    class FakeAsyncClient:
        next_status: int | None = 200
        raise_error: bool = False

        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

        async def __aenter__(self) -> Self:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def post(self, *args: object, **kwargs: object) -> FakeResponse:
            if self.raise_error:
                raise httpx.ConnectError("Backend down")
            assert self.next_status is not None
            return FakeResponse(self.next_status)

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)

    FakeAsyncClient.next_status = 200
    FakeAsyncClient.raise_error = False
    assert asyncio.run(bot_api_client.confirm_telegram_link("tok1", 123)) == (True, 200)

    FakeAsyncClient.next_status = 404
    assert asyncio.run(bot_api_client.confirm_telegram_link("bad", 123)) == (False, 404)

    FakeAsyncClient.raise_error = True
    assert asyncio.run(bot_api_client.confirm_telegram_link("tok1", 123)) == (False, None)


def test_render_config_database_url_and_bot_settings_isolation() -> None:
    """Render `DATABASE_URL` prefiksini moslashtirish, `DEBUG=False`, CORS va `BotSettings` izolyatsiyasi."""
    assert (
        normalize_postgres_url("postgres://u:p@host:5432/navbatgo")
        == "postgresql+psycopg://u:p@host:5432/navbatgo"
    )
    assert (
        normalize_postgres_url("postgresql://u:p@host:5432/navbatgo")
        == "postgresql+psycopg://u:p@host:5432/navbatgo"
    )
    assert (
        normalize_postgres_url("postgresql+psycopg://u:p@host:5432/navbatgo")
        == "postgresql+psycopg://u:p@host:5432/navbatgo"
    )

    prod_settings = Settings(
        _env_file=None,
        DATABASE_URL="postgres://u:p@render-db:5432/navbatgo",
        JWT_SECRET_KEY="a" * 32,
        CORS_ORIGINS="https://navbatgo.uz, https://app.navbatgo.uz ",
    )
    assert prod_settings.DATABASE_URL == "postgresql+psycopg://u:p@render-db:5432/navbatgo"
    assert prod_settings.DEBUG is False
    assert prod_settings.cors_origins_list == [
        "https://navbatgo.uz",
        "https://app.navbatgo.uz",
    ]

    # BotSettings DB va JWT o‘zgaruvchilarisiz ham mustaqil ishga tushadi (Render Worker)
    isolated_bot = bot_api_client.BotSettings(
        _env_file=None,
        TELEGRAM_BOT_TOKEN="123:abc",
        BOT_API_SECRET="secret",
        BACKEND_API_URL="https://navbatgo-api.onrender.com/api/v1",
    )
    assert isolated_bot.BACKEND_API_URL == "https://navbatgo-api.onrender.com/api/v1"


def test_telegram_webhook_secret_and_start_deep_link_flow(
    client: TestClient,
    client_user: User,
    provider_user: User,
    auth_headers: Callable[[User], dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Webhook secret tekshiruvi, `/start <token>`, qayta ishlatish, band `chat_id` va boshqa update’lar."""
    monkeypatch.setattr(settings, "BOT_API_SECRET", "webhook-secret-key")
    monkeypatch.setattr(settings, "TELEGRAM_BOT_USERNAME", "NavbatGoBot")

    sent: list[tuple[int, str]] = []
    monkeypatch.setattr(
        telegram_notifications,
        "send_message",
        lambda chat_id, text: (sent.append((chat_id, text)), True)[1],
    )

    link_resp = client.post("/api/v1/telegram/link", headers=auth_headers(client_user))
    assert link_resp.status_code == 200
    token = link_resp.json()["link"].split("?start=", 1)[1]

    # 1) Secret header yo‘q yoki noto‘g‘ri -> 403
    no_secret = client.post(
        "/api/v1/telegram/webhook",
        json={"update_id": 1, "message": {"chat": {"id": 90001}, "text": f"/start {token}"}},
    )
    assert no_secret.status_code == 403

    wrong_secret = client.post(
        "/api/v1/telegram/webhook",
        headers={"X-Telegram-Bot-Api-Secret-Token": "wrong-secret"},
        json={"update_id": 2, "message": {"chat": {"id": 90001}, "text": f"/start {token}"}},
    )
    assert wrong_secret.status_code == 403
    assert sent == []

    webhook_headers = {"X-Telegram-Bot-Api-Secret-Token": "webhook-secret-key"}

    # 2) To‘g‘ri secret + `/start <token>` -> hisob bog‘lanadi va javob yuboriladi
    ok_resp = client.post(
        "/api/v1/telegram/webhook",
        headers=webhook_headers,
        json={
            "update_id": 3,
            "message": {
                "message_id": 10,
                "chat": {"id": 90001, "type": "private"},
                "text": f"/start {token}",
            },
        },
    )
    assert ok_resp.status_code == 200
    assert ok_resp.json() == {"status": "ok"}
    assert client.get("/api/v1/auth/me", headers=auth_headers(client_user)).json()["telegram_linked"] is True
    assert len(sent) == 1
    assert sent[-1][0] == 90001
    assert "✅ Hisobingiz bog‘landi!" in sent[-1][1]

    # 3) Qayta ishlatilgan token -> 200 (Telegram retry qilmasligi uchun), foydalanuvchiga ogohlantirish
    reuse_resp = client.post(
        "/api/v1/telegram/webhook",
        headers=webhook_headers,
        json={"update_id": 4, "message": {"chat": {"id": 90001}, "text": f"/start {token}"}},
    )
    assert reuse_resp.status_code == 200
    assert len(sent) == 2
    assert "❌ Bog‘lash havolasi yaroqsiz" in sent[-1][1]

    # 4) Allaqachon band chat_id ni boshqa user tokeni bilan bog‘lashga urinish
    provider_token = (
        client.post("/api/v1/telegram/link", headers=auth_headers(provider_user))
        .json()["link"]
        .split("?start=", 1)[1]
    )
    conflict_resp = client.post(
        "/api/v1/telegram/webhook",
        headers=webhook_headers,
        json={
            "update_id": 5,
            "message": {"chat": {"id": 90001}, "text": f"/start@NavbatGoBot {provider_token}"},
        },
    )
    assert conflict_resp.status_code == 200
    assert client.get("/api/v1/auth/me", headers=auth_headers(provider_user)).json()["telegram_linked"] is False
    assert len(sent) == 3
    assert "allaqachon boshqa akkauntga bog‘langan" in sent[-1][1]

    # 5) Oddiy `/start` (tokensiz) -> xush kelibsiz yo‘riqnomasi
    plain_start = client.post(
        "/api/v1/telegram/webhook",
        headers=webhook_headers,
        json={"update_id": 6, "message": {"chat": {"id": 90002}, "text": "/start"}},
    )
    assert plain_start.status_code == 200
    assert len(sent) == 4
    assert sent[-1][0] == 90002
    assert "👋 NavbatGo botiga xush kelibsiz!" in sent[-1][1]

    # 6) Boshqa matn yoki messagesiz update -> 200, xabar yuborilmaydi
    assert (
        client.post(
            "/api/v1/telegram/webhook",
            headers=webhook_headers,
            json={"update_id": 7, "message": {"chat": {"id": 90002}, "text": "Salom"}},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/telegram/webhook",
            headers=webhook_headers,
            json={"update_id": 8},
        ).status_code
        == 200
    )
    assert len(sent) == 4


def test_set_telegram_webhook_handles_config_and_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`set_telegram_webhook` bo‘sh URL, yetishmayotgan kalit, muvaffaqiyat va tarmoq xatosini to‘g‘ri boshqaradi."""
    called: list[tuple[str, dict[str, object]]] = []

    class OkResponse:
        def raise_for_status(self) -> None:
            return None

    def fake_post(url: str, *, json: dict[str, object], timeout: float) -> OkResponse:
        called.append((url, json))
        return OkResponse()

    monkeypatch.setattr(httpx, "post", fake_post)

    # 1) URL bo‘sh -> chaqirmaydi, False
    monkeypatch.setattr(settings, "TELEGRAM_WEBHOOK_URL", "")
    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "bot-token")
    monkeypatch.setattr(settings, "BOT_API_SECRET", "bot-secret")
    assert _REAL_SET_TELEGRAM_WEBHOOK() is False
    assert called == []

    # 2) Token yoki secret bo‘sh -> chaqirmaydi, False
    monkeypatch.setattr(settings, "TELEGRAM_WEBHOOK_URL", "https://navbatgo.onrender.com/api/v1/telegram/webhook")
    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "")
    assert _REAL_SET_TELEGRAM_WEBHOOK() is False
    assert called == []

    # 3) To‘liq sozlangan -> setWebhook yuboriladi va True
    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "bot-token")
    assert _REAL_SET_TELEGRAM_WEBHOOK() is True
    assert len(called) == 1
    assert called[0][0] == "https://api.telegram.org/botbot-token/setWebhook"
    assert called[0][1] == {
        "url": "https://navbatgo.onrender.com/api/v1/telegram/webhook",
        "secret_token": "bot-secret",
        "allowed_updates": ["message"],
    }

    # 4) Tarmoq xatosi -> exception ko‘tarmasdan False qaytaradi
    def failing_post(*args: object, **kwargs: object) -> None:
        raise httpx.ConnectError("Telegram unreachable")

    monkeypatch.setattr(httpx, "post", failing_post)
    assert _REAL_SET_TELEGRAM_WEBHOOK() is False
