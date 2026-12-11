# NavbatGo — loyiha progressi

- **Joriy kun:** 4 (yakunlandi — 6/6 commit bajarildi, `main` ga merge kutilmoqda)
- **Joriy branch:** `feature/day-04-booking-lifecycle`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **3-kun ⭐ (`feature/day-03-slots-catalog`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **4-kun ⭐ (`feature/day-04-booking-lifecycle`, 6/6 commit) to‘liq bajarildi:**
  - `Appointment` modeli + `uq_active_appointment_per_slot` partial unique index + Alembic migratsiyasi (`c8b4d1bac0fd`).
  - `booking_service.book()` (`SELECT ... FOR UPDATE`, BR-1, BR-6…BR-9, BR-12) va `provider_service.py` da BR-15 (`service_has_appointments`).
  - `POST /api/v1/appointments` (`201 Created`).
  - `ALLOWED_TRANSITIONS` status mashinasi, `booking_service.confirm()` va `POST /api/v1/provider/appointments/{id}/confirm`.
  - Ikki tomondan bekor qilish (BR-5, BR-10): `POST /api/v1/appointments/{id}/cancel` (`reason` ixtiyoriy) va `POST /api/v1/provider/appointments/{id}/cancel` (`reason` majburiy 3–500).
  - `GET /api/v1/appointments/my`, `GET /api/v1/appointments/{id}` (BR-3), `GET /api/v1/provider/appointments` (BR-2) — barchasi `joinedload()` bilan.

## Hozirgi vazifa
- 4-kunning barcha 6 ta commit’i yakunlandi; `main` ga merge (va push) kutilmoqda.

## Keyingi qadam
- `feature/day-04-booking-lifecycle` branch’ini `main` ga merge qilish (foydalanuvchi tasdig‘i bilan).
- **5-kun (`feature/day-05-booking-permission-tests`, 4 ta commit):** `tests/test_booking.py` (8 ta band qilish + 6 ta status/bekor qilish majburiy testlari), `tests/test_permissions.py` (§14.1 401/403/404 matritsasi), SQL log’lar bilan N+1 tekshiruvi.

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
