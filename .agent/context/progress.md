# NavbatGo — loyiha progressi

- **Joriy kun:** 6 (jarayonda — 3/6 commit bajarildi)
- **Joriy branch:** `feature/day-06-telegram-reminders`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **3-kun ⭐ (`feature/day-03-slots-catalog`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **4-kun ⭐ (`feature/day-04-booking-lifecycle`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **5-kun (`feature/day-05-booking-permission-tests`, 4/4 commit):** `main` ga merge va `origin/main` ga push qilindi (95 ta test yashil).
- **6-kun (`feature/day-06-telegram-reminders`) 135–137-bandlar bajarildi:**
  - `app/schemas/telegram.py` va `app/api/v1/telegram.py` (`POST /api/v1/telegram/link`, `POST /api/v1/telegram/confirm` — `X-Bot-Secret` `secrets.compare_digest` bilan).
  - `app/notifications/messages.py` (T1–T4 sof formatlash funksiyalari) va `app/notifications/telegram.py` (`httpx` + xatoga chidamli `notify_*` funksiyalari yangi `SessionLocal()` bilan).
  - `appointments.py` va `provider.py` ga `BackgroundTasks` orqali T1, T2, T3 ulandi; `tests/conftest.py` da `autouse` Telegram mock qo‘shildi.

## Hozirgi vazifa
- 6-kunning 135–137-bandlari yakunlandi; qolgan 138–140-bandlar uchun foydalanuvchi buyrug‘i kutilmoqda.

## Keyingi qadam
- **6-kun davomi (`feature/day-06-telegram-reminders`, qolgan 3 ta commit — 138–140-bandlar):**
  - 138-band: `aiogram 3` Telegram boti (`bot/api_client.py`, `bot/handlers.py`, `bot/main.py`).
  - 139-band: eslatmalar skripti (`app/jobs/send_reminders.py`, T4).
  - 140-band: `tests/test_telegram.py` (§19 dagi oxirgi 3 ta majburiy test + `messages.py` birlik testlari).

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
