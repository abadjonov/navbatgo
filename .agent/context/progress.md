# NavbatGo — loyiha progressi

- **Joriy kun:** 1 (jarayonda — 3/8 commit bajarildi)
- **Joriy branch:** `feature/day-01-setup-auth`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-09

## Bajarilgan
- `.agent/` konfiguratsiyasi to‘liq yaratildi (14 ta rule, 11 ta skill, 6 ta reference, 2 ta context fayli).
- 7 kunlik `PLAN.md` (har kun alohida branch, 1 checkbox = 1 commit) yozildi va `.agent/rules/10-git-and-secrets.md` hamda `navbatgo-daily-plan` skill’i unga moslashtirildi.
- `.gitignore` FastAPI loyihasi qoidalariga moslashtirildi va `main` branch’da commit/push qilindi.
- **1-kun (`feature/day-01-setup-auth`) 40–42-bandlar bajarildi:**
  - `requirements.txt` (tasdiqlangan stek + `tzdata`, `pydantic[email]`, `python-multipart`) va `.env.example` (`README.md` §17) yaratildi, paketlar `venv\` ga o‘rnatildi.
  - `app/core/config.py`, `app/core/exceptions.py`, `app/core/time.py`, `app/core/database.py` yozildi.
  - `app/main.py` (`FastAPI`, `CORSMiddleware`, global `BusinessError` handler, `GET /health`) yaratildi va `TestClient` hamda `ruff` bilan tekshirildi.

## Hozirgi vazifa
- 1-kunning 40–42-bandlari yakunlandi; keyingi bandlar uchun foydalanuvchi buyrug‘i kutilmoqda.

## Keyingi qadam
- **1-kun davomi (`feature/day-01-setup-auth`, qolgan 5 ta commit — 43–47-bandlar):**
  - 43-band: Alembic sozlash (`alembic.ini`, `alembic/env.py`).
  - 44-band: `User` modeli va boshlang‘ich migratsiya.
  - 45-band: `app/core/security.py` (`pwdlib[argon2]` + `PyJWT`).
  - 46-band: Auth sxemalari, `deps.py` va `/api/v1/auth/*` endpointlari.
  - 47-band: `tests/conftest.py` va `tests/test_auth.py` (5 ta majburiy test).

## Ma’lum muammolar / TODO
- Lokal ishga tushirish va Alembic migratsiyalari (43-band) uchun `.env.example` dan haqiqiy `.env` nusxalab, PostgreSQL ulanish qiymatlarini (`DATABASE_URL`, `TEST_DATABASE_URL`) kiritish kerak bo‘ladi.
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
