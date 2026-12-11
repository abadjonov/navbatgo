# NavbatGo — loyiha progressi

- **Joriy kun:** 2 (jarayonda — 4/6 commit bajarildi)
- **Joriy branch:** `feature/day-02-provider-working-hours`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge qilindi va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`) 61–64-bandlar bajarildi:**
  - `ServiceProvider` va `Service` modellari (`ProviderCategory`, `price >= 0`, `duration_minutes 5..480` check constraint’lar) + Alembic migratsiyasi (`48523e4d066c`).
  - `get_current_provider` (BR-17 → `400 profile_required`), `app/schemas/provider.py`, `app/services/provider_service.py` va `POST/GET/PATCH /api/v1/provider/profile` (`409 profile_exists`).
  - `app/schemas/service.py` va `GET/POST/PATCH/DELETE /api/v1/provider/services` (BR-2 egasi filtri `404`, BR-15 `409 service_has_appointments`).
  - `WorkingHours` modeli (`UniqueConstraint(provider_id, weekday)`, `weekday 0..6`) + Alembic migratsiyasi (`8a23a4616e11`).

## Hozirgi vazifa
- 2-kunning 61–64-bandlari yakunlandi; qolgan 65–66-bandlar uchun foydalanuvchi buyrug‘i kutilmoqda.

## Keyingi qadam
- **2-kun davomi (`feature/day-02-provider-working-hours`, qolgan 2 ta commit — 65–66-bandlar):**
  - 65-band: `app/schemas/working_hours.py` (BR-16) va `GET/PUT /api/v1/provider/working-hours`.
  - 66-band: `tests/conftest.py` ga `provider_profile` va `service` fixture’larini qo‘shish + `tests/test_provider.py` (§19 dagi 5 ta majburiy Provider testi).

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
