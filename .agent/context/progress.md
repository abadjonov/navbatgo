# NavbatGo — loyiha progressi

- **Joriy kun:** 3 (jarayonda — 3/6 commit bajarildi)
- **Joriy branch:** `feature/day-03-slots-catalog`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **3-kun ⭐ (`feature/day-03-slots-catalog`) 80–82-bandlar bajarildi:**
  - `TimeSlot` modeli (`SlotStatus`, `UniqueConstraint(provider_id, start_at)`, `CheckConstraint(end_at > start_at)`, `Index(provider_id, start_at)`) + Alembic migratsiyasi (`340118937116`).
  - `app/schemas/time_slot.py`, `app/services/slot_service.py` va `GET/POST /provider/slots`, `PATCH/DELETE /provider/slots/{slot_id}` (BR-13 kesishish `409 slot_overlap`, BR-14 `409 slot_booked`, naive datetime → `422`).
  - `slot_service.generate_slots()` (`ZoneInfo(settings.TIMEZONE)`, ≤ 30 kun, 15–240 daq, dam olish/o‘tmish/kesishish o‘tkazish, idempotentlik) va `POST /api/v1/provider/slots/generate` (`201`).

## Hozirgi vazifa
- 3-kunning 80–82-bandlari yakunlandi; qolgan 83–85-bandlar uchun foydalanuvchi buyrug‘i kutilmoqda.

## Keyingi qadam
- **3-kun davomi (`feature/day-03-slots-catalog`, qolgan 3 ta commit — 83–85-bandlar):**
  - 83-band: `app/schemas/common.py` (`Page[T]` pagination va `ErrorResponse`).
  - 84-band: `app/api/v1/catalog.py` (`GET /providers`, `GET /providers/{id}`, `GET /providers/{id}/services`, `GET /providers/{id}/slots` BR-4 va BR-8).
  - 85-band: `tests/conftest.py` ga `available_slot` fixture + `tests/test_slots.py` (§19 dagi 5 ta majburiy slot testi + katalog testlari).

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
