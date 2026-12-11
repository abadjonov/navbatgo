# NavbatGo — loyiha progressi

- **Joriy kun:** 2 (yakunlandi — 6/6 commit bajarildi, `main` ga merge kutilmoqda)
- **Joriy branch:** `feature/day-02-provider-working-hours`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`, 6/6 commit) to‘liq bajarildi:**
  - `ServiceProvider` va `Service` modellari + Alembic migratsiyasi (`48523e4d066c`).
  - `get_current_provider` (BR-17 → `400 profile_required`), `app/schemas/provider.py`, `app/services/provider_service.py` va `POST/GET/PATCH /api/v1/provider/profile` (`409 profile_exists`).
  - `app/schemas/service.py` va `GET/POST/PATCH/DELETE /api/v1/provider/services` (BR-2 egasi filtri `404`, BR-15 `409 service_has_appointments`).
  - `WorkingHours` modeli + Alembic migratsiyasi (`8a23a4616e11`).
  - `app/schemas/working_hours.py` (BR-16) va `GET/PUT /api/v1/provider/working-hours` (tranzaksion upsert).
  - `tests/conftest.py` (`provider_profile`, `service` fixture’lari) va `tests/test_provider.py` (5 ta majburiy + 4 ta qo‘shimcha test).

## Hozirgi vazifa
- 2-kunning barcha 6 ta commit’i yakunlandi; `main` ga merge (va push) kutilmoqda.

## Keyingi qadam
- `feature/day-02-provider-working-hours` branch’ini `main` ga merge qilish (foydalanuvchi tasdig‘i bilan).
- **3-kun ⭐ (`feature/day-03-slots-catalog`, 6 ta commit):** `TimeSlot` modeli + migratsiya, qo‘lda slot + BR-13 kesishish + BR-14 bloklash/o‘chirish, slotlar generatsiyasi algoritmi (§7.4), `Page[T]` pagination, ochiq katalog (`/providers`, `/services`, `/slots` BR-4 va BR-8), `tests/test_slots.py`.

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
