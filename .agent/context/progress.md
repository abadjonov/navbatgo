# NavbatGo — loyiha progressi

- **Joriy kun:** 6 (yakunlandi — 6/6 commit bajarildi, `main` ga merge kutilmoqda)
- **Joriy branch:** `feature/day-06-telegram-reminders`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **3-kun ⭐ (`feature/day-03-slots-catalog`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **4-kun ⭐ (`feature/day-04-booking-lifecycle`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **5-kun (`feature/day-05-booking-permission-tests`, 4/4 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **6-kun (`feature/day-06-telegram-reminders`, 6/6 commit) to‘liq bajarildi:**
  - `POST /api/v1/telegram/link` va `POST /api/v1/telegram/confirm` (`X-Bot-Secret`, `secrets.compare_digest`).
  - `app/notifications/messages.py` (T1–T4 sof formatlash) va `app/notifications/telegram.py` (`httpx` + xatoga chidamli `notify_*` yangi `SessionLocal()` bilan).
  - `BackgroundTasks` T1–T3 navbat endpointlariga ulandi.
  - `aiogram 3` bot (`bot/api_client.py`, `bot/handlers.py`, `bot/main.py` — DB’ga to‘g‘ridan-to‘g‘ri ulanmaydi).
  - T4 eslatmalar skripti (`app/jobs/send_reminders.py`).
  - `tests/test_telegram.py` (§19 dagi oxirgi 3 ta majburiy test + `messages.py` va `bot` testlari — jami **32/32** majburiy test to‘liq qoplandi!).

## Hozirgi vazifa
- 6-kunning barcha 6 ta commit’i yakunlandi; `main` ga merge (va push) kutilmoqda.

## Keyingi qadam
- `feature/day-06-telegram-reminders` branch’ini `main` ga merge qilish (foydalanuvchi tasdig‘i bilan).
- **7-kun (`feature/day-07-polish-deploy-defense`, 5 ta commit):** Swagger polish, BR-1…BR-17 auditi, `gunicorn` + Render deploy, yakuniy `README.md`, §27 checklist va 9 ta himoya savoli.

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
