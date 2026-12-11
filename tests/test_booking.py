"""Navbat band qilish, status o‘tishlari va bekor qilish (BR-1, BR-4…BR-12, BR-15) testlari."""

from collections.abc import Callable
from datetime import timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.core.time import get_utc_now
from app.models import (
    ProviderCategory,
    Service,
    ServiceProvider,
    SlotStatus,
    TimeSlot,
    User,
    UserRole,
)


def _create_second_client(db: Session) -> User:
    """Ikkinchi mijozni yaratadi."""
    user = User(
        email="client2@example.com",
        hashed_password=hash_password("Client2Pass123!"),
        full_name="Bobur Aliyev",
        phone_number="+998909991122",
        role=UserRole.CLIENT,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _create_other_provider_service(db: Session) -> Service:
    """Boshqa provider va uning faol xizmatini yaratadi."""
    other_user = User(
        email="other_booking_provider@example.com",
        hashed_password=hash_password("OtherProv123!"),
        full_name="Boshqa Usta",
        phone_number="+998908887766",
        role=UserRole.PROVIDER,
    )
    db.add(other_user)
    db.commit()
    db.refresh(other_user)

    other_provider = ServiceProvider(
        user_id=other_user.id,
        business_name="PC Doctor",
        category=ProviderCategory.REPAIR,
        address="Toshkent, Yunusobod",
        phone_number="+998908887766",
    )
    db.add(other_provider)
    db.commit()
    db.refresh(other_provider)

    other_service = Service(
        provider_id=other_provider.id,
        name="Noutbuk tozalash",
        price=120000,
        duration_minutes=30,
        is_active=True,
    )
    db.add(other_service)
    db.commit()
    db.refresh(other_service)
    return other_service


def test_book_available_slot_returns_201_and_marks_booked(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Mijoz bo‘sh slotni band qiladi (`201`, `status=pending`) va slot `booked` bo‘ladi."""
    resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={
            "service_id": service.id,
            "time_slot_id": available_slot.id,
            "note": "Soqolni ham to‘g‘rilab bersangiz",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "pending"
    assert body["service_name"] == service.name
    assert body["price"] == service.price
    assert body["note"] == "Soqolni ham to‘g‘rilab bersangiz"
    assert body["provider"]["id"] == provider_profile.id
    assert body["provider"]["business_name"] == provider_profile.business_name

    db.expire_all()
    updated_slot = db.get(TimeSlot, available_slot.id)
    assert updated_slot is not None
    assert updated_slot.status == SlotStatus.BOOKED


def test_book_already_booked_slot_returns_409(
    client: TestClient,
    db: Session,
    client_user: User,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Band qilingan slotni ikkinchi mijoz band qila olmaydi (`409 slot_not_available`, BR-1)."""
    first = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert first.status_code == 201

    second_client = _create_second_client(db)
    second = client.post(
        "/api/v1/appointments",
        headers=auth_headers(second_client),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert second.status_code == 409
    assert second.json()["code"] == "slot_not_available"


def test_booked_slot_hidden_from_public_slots(
    client: TestClient,
    client_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Band qilingan slot ochiq slotlar ro‘yxatida ko‘rinmaydi (BR-4)."""
    before = client.get(f"/api/v1/providers/{provider_profile.id}/slots").json()
    assert [item["id"] for item in before] == [available_slot.id]

    book_resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert book_resp.status_code == 201

    after = client.get(f"/api/v1/providers/{provider_profile.id}/slots").json()
    assert after == []


def test_book_past_slot_returns_400(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """O‘tgan yoki boshlanib ketgan slotni band qilib bo‘lmaydi (`400 slot_in_past`, BR-6)."""
    past_start = get_utc_now() - timedelta(hours=2)
    past_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=past_start,
        end_at=past_start + timedelta(minutes=30),
        status=SlotStatus.AVAILABLE,
    )
    db.add(past_slot)
    db.commit()
    db.refresh(past_slot)

    resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": service.id, "time_slot_id": past_slot.id},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == "slot_in_past"


def test_book_slot_with_other_provider_service_returns_400(
    client: TestClient,
    db: Session,
    client_user: User,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Boshqa provider’ning xizmati bilan slotni band qilib bo‘lmaydi (`400 slot_service_mismatch`, BR-7)."""
    other_service = _create_other_provider_service(db)

    resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": other_service.id, "time_slot_id": available_slot.id},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == "slot_service_mismatch"


def test_book_inactive_service_returns_400(
    client: TestClient,
    db: Session,
    client_user: User,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Nofaol (`is_active=False`) xizmatni band qilib bo‘lmaydi (`400 service_inactive`, BR-9)."""
    service.is_active = False
    db.commit()

    resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == "service_inactive"


def test_book_service_too_long_returns_400(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_profile: ServiceProvider,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Xizmat davomiyligi slot davomiyligidan katta bo‘lsa `400 service_too_long` (BR-8)."""
    long_service = Service(
        provider_id=provider_profile.id,
        name="Murakkab parvarish",
        price=200000,
        duration_minutes=60,
        is_active=True,
    )
    db.add(long_service)
    db.commit()
    db.refresh(long_service)

    resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": long_service.id, "time_slot_id": available_slot.id},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == "service_too_long"


def test_appointment_preserves_service_name_and_price_snapshot(
    client: TestClient,
    client_user: User,
    provider_user: User,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Xizmat nomi va narxi keyin o‘zgarsa ham navbatdagi nusxa o‘zgarmaydi (BR-12)."""
    book_resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert book_resp.status_code == 201
    appointment_id = book_resp.json()["id"]

    patch_resp = client.patch(
        f"/api/v1/provider/services/{service.id}",
        headers=auth_headers(provider_user),
        json={"name": "VIP Soch olish", "price": 150000},
    )
    assert patch_resp.status_code == 200

    detail = client.get(
        f"/api/v1/appointments/{appointment_id}",
        headers=auth_headers(client_user),
    )
    assert detail.status_code == 200
    assert detail.json()["service_name"] == "Soch olish"
    assert detail.json()["price"] == 80000


def test_provider_cannot_book_appointment_returns_403(
    client: TestClient,
    provider_user: User,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Provider rolidagi foydalanuvchi navbat band qila olmaydi (`403`)."""
    resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(provider_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert resp.status_code == 403


def test_book_blocked_or_missing_slot_and_missing_service(
    client: TestClient,
    db: Session,
    client_user: User,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Bloklangan slot `409 slot_not_available`, topilmagan slot `404 slot_not_found`, yo‘q xizmat `404`."""
    headers = auth_headers(client_user)

    available_slot.status = SlotStatus.BLOCKED
    db.commit()
    resp_blocked = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert resp_blocked.status_code == 409
    assert resp_blocked.json()["code"] == "slot_not_available"

    resp_no_slot = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={"service_id": service.id, "time_slot_id": 999999},
    )
    assert resp_no_slot.status_code == 404
    assert resp_no_slot.json()["code"] == "slot_not_found"

    resp_no_service = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={"service_id": 999999, "time_slot_id": available_slot.id},
    )
    assert resp_no_service.status_code == 404
