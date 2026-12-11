# NavbatGo — loyiha progressi

- **Joriy kun:** 3 (yakunlandi — 6/6 commit bajarildi, `main` ga merge kutilmoqda)
- **Joriy branch:** `feature/day-03-slots-catalog`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **3-kun ⭐ (`feature/day-03-slots-catalog`, 6/6 commit) to‘liq bajarildi:**
  - `TimeSlot` modeli + Alembic migratsiyasi (`340118937116`).
  - Qo‘lda slot CRUD, BR-13 kesishish (`409 slot_overlap`) va BR-14 bloklash/o‘chirish (`409 slot_booked`).
  - Ish vaqti asosida idempotent slotlar generatsiyasi algoritmi (`POST /api/v1/provider/slots/generate`, `ZoneInfo(settings.TIMEZONE)`).
  - `app/schemas/common.py` (`Page[T]`, `ErrorResponse`).
  - Ochiq katalog (`GET /providers`, `GET /providers/{id}`, `GET /providers/{id}/services`, `GET /providers/{id}/slots` — BR-4 va BR-8).
  - `tests/conftest.py` (`available_slot` fixture) va `tests/test_slots.py` (5 ta majburiy + 4 ta qo‘shimcha test).

## Hozirgi vazifa
- 3-kunning barcha 6 ta commit’i yakunlandi; `main` ga merge (va push) kutilmoqda.

## Keyingi qadam
- `feature/day-03-slots-catalog` branch’ini `main` ga merge qilish (foydalanuvchi tasdig‘i bilan).
- **4-kun ⭐ (`feature/day-04-booking-lifecycle`, 6 ta commit):** `Appointment` modeli + `uq_active_appointment_per_slot` partial unique index, `booking_service.book` (`SELECT ... FOR UPDATE`, BR-1, BR-6…BR-9, BR-12), `ALLOWED_TRANSITIONS`, `confirm`, ikki tomondan `cancel` (BR-5, BR-10), mijoz va provider navbatlar ro‘yxati (`selectinload`/`joinedload`).

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
