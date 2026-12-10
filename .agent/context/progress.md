# NavbatGo — loyiha progressi

- **Joriy kun:** 1 (jarayonda — 5/8 commit bajarildi)
- **Joriy branch:** `feature/day-01-setup-auth`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-10

## Bajarilgan
- `.agent/` konfiguratsiyasi to‘liq yaratildi (14 ta rule, 11 ta skill, 6 ta reference, 2 ta context fayli).
- 7 kunlik `PLAN.md` (har kun alohida branch, 1 checkbox = 1 commit) yozildi va `.agent/rules/10-git-and-secrets.md` hamda `navbatgo-daily-plan` skill’i unga moslashtirildi.
- `.gitignore` FastAPI loyihasi qoidalariga moslashtirildi va `main` branch’da commit/push qilindi.
- **1-kun (`feature/day-01-setup-auth`) 40–44-bandlar bajarildi:**
  - `requirements.txt` (tasdiqlangan stek + `tzdata`, `pydantic[email]`, `python-multipart`) va `.env.example` (`README.md` §17) yaratildi, paketlar `venv\` ga o‘rnatildi.
  - `app/core/config.py`, `app/core/exceptions.py`, `app/core/time.py`, `app/core/database.py` yozildi.
  - `app/main.py` (`FastAPI`, `CORSMiddleware`, global `BusinessError` handler, `GET /health`) yaratildi va tekshirildi.
  - Alembic sozlandi (`alembic.ini`, `alembic/env.py` `settings.DATABASE_URL` va `Base.metadata` ga ulandi).
  - `app/models/user.py` (`User`, `UserRole`) va boshlang‘ich migratsiya (`d0797ce4a3d8_create_users_table.py`) yaratilib, `upgrade head` → `downgrade -1` → `upgrade head` sinovidan o‘tkazildi.

## Hozirgi vazifa
- 1-kunning 43–44-bandlari yakunlandi; keyingi bandlar uchun foydalanuvchi buyrug‘i kutilmoqda.

## Keyingi qadam
- **1-kun davomi (`feature/day-01-setup-auth`, qolgan 3 ta commit — 45–47-bandlar):**
  - 45-band: `app/core/security.py` (`pwdlib[argon2]` + `PyJWT`).
  - 46-band: Auth sxemalari, `deps.py` va `/api/v1/auth/*` endpointlari.
  - 47-band: `tests/conftest.py` va `tests/test_auth.py` (5 ta majburiy test).

## Ma’lum muammolar / TODO
- **Xavfsizlik eslatmasi:** `.env.example` faylida commit qilinmagan haqiqiy maxfiy qiymatlar bor — ularni `.env` ga ko‘chirib, `.env.example` ni asl namunaviy holatiga qaytarish kerak.
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
