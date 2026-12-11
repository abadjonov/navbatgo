# NavbatGo — loyiha progressi

- **Joriy kun:** 4 (jarayonda — 3/6 commit bajarildi)
- **Joriy branch:** `feature/day-04-booking-lifecycle`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **3-kun ⭐ (`feature/day-03-slots-catalog`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **4-kun ⭐ (`feature/day-04-booking-lifecycle`) 99–101-bandlar bajarildi:**
  - `Appointment` modeli (`AppointmentStatus`, `CancelledBy`, `service_name`/`price` nusxa ustunlari, `ondelete="RESTRICT"`, `uq_active_appointment_per_slot` partial unique index) + Alembic migratsiyasi (`c8b4d1bac0fd`).
  - `app/schemas/appointment.py`, `app/services/booking_service.py` (`book` — `SELECT ... FOR UPDATE`, BR-1, BR-6…BR-9, BR-12) va `provider_service.py` da BR-15 (`service_has_appointments`) bog‘lanishi.
  - `app/api/v1/appointments.py` (`POST /api/v1/appointments`, `201 Created`, `require_role(CLIENT)`) va `app/main.py` ga ulash.

## Hozirgi vazifa
- 4-kunning 99–101-bandlari yakunlandi; qolgan 102–104-bandlar uchun foydalanuvchi buyrug‘i kutilmoqda.

## Keyingi qadam
- **4-kun davomi (`feature/day-04-booking-lifecycle`, qolgan 3 ta commit — 102–104-bandlar):**
  - 102-band: `ALLOWED_TRANSITIONS` status mashinasi, `booking_service.confirm()` va `POST /provider/appointments/{id}/confirm`.
  - 103-band: ikki tomondan bekor qilish (`booking_service.cancel()`, BR-5, BR-10), `POST /appointments/{id}/cancel` (`reason` ixtiyoriy) va `POST /provider/appointments/{id}/cancel` (`reason` majburiy 3–500).
  - 104-band: `GET /appointments/my`, `GET /appointments/{id}` (BR-3), `GET /provider/appointments` (BR-2), `selectinload`/`joinedload`.

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
