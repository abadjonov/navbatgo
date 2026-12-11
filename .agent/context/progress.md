# NavbatGo — loyiha progressi

- **Joriy kun:** 5 (yakunlandi — 4/4 commit bajarildi, `main` ga merge kutilmoqda)
- **Joriy branch:** `feature/day-05-booking-permission-tests`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-11

## Bajarilgan
- `.agent/` konfiguratsiyasi va 7 kunlik `PLAN.md` yaratildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **2-kun (`feature/day-02-provider-working-hours`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **3-kun ⭐ (`feature/day-03-slots-catalog`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **4-kun ⭐ (`feature/day-04-booking-lifecycle`, 6/6 commit):** `main` ga merge va `origin/main` ga push qilindi.
- **5-kun (`feature/day-05-booking-permission-tests`, 4/4 commit) to‘liq bajarildi:**
  - `tests/test_booking.py`: barcha 8 ta majburiy band qilish testi + 6 ta majburiy status/bekor qilish/qayta band qilish testi + BR-8/BR-15/`appointment_started` + 10 ta navbatli N+1 SQL regressiya testi (21 ta test).
  - `tests/test_permissions.py`: §14.1 rollar va “faqat o‘ziniki” 401/403/404 ruxsatlar matritsasi (46 ta test).
  - Jami 95 ta test (Telegram’dan tashqari §19 dagi barcha 29 ta majburiy test) 100% yashil, N+1 so‘rovlar yo‘q.

## Hozirgi vazifa
- 5-kunning barcha 4 ta commit’i yakunlandi; `main` ga merge (va push) kutilmoqda.

## Keyingi qadam
- `feature/day-05-booking-permission-tests` branch’ini `main` ga merge qilish (foydalanuvchi tasdig‘i bilan).
- **6-kun (`feature/day-06-telegram-reminders`, 6 ta commit):** `/api/v1/telegram/link` + `/confirm`, `app/notifications/` (`messages.py`, `telegram.py`), `BackgroundTasks` T1–T3, `aiogram 3` bot (`bot/*`), `app/jobs/send_reminders.py` (T4), `tests/test_telegram.py` (§19 dagi oxirgi 3 ta majburiy test).

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi).
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
