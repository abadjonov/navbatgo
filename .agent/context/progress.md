# NavbatGo — loyiha progressi

- **Joriy kun:** 1 (yakunlandi — 8/8 commit bajarildi, `main` ga merge kutilmoqda)
- **Joriy branch:** `feature/day-01-setup-auth`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-10

## Bajarilgan
- `.agent/` konfiguratsiyasi to‘liq yaratildi (14 ta rule, 11 ta skill, 6 ta reference, 2 ta context fayli).
- 7 kunlik `PLAN.md` (har kun alohida branch, 1 checkbox = 1 commit) yozildi.
- **1-kun (`feature/day-01-setup-auth`, 8/8 commit) to‘liq bajarildi:**
  - `requirements.txt`, `.env.example`, `.gitignore` sozlandi va `venv\` ga paketlar o‘rnatildi.
  - `app/core/` (`config.py`, `exceptions.py`, `time.py`, `database.py`, `security.py`) yozildi.
  - `app/main.py` (`FastAPI`, `CORSMiddleware`, `BusinessError` handler, `/health`, `/api/v1/auth` router) tayyorlandi.
  - Alembic sozlandi (`alembic.ini`, `alembic/env.py`) va `User` modeli + boshlang‘ich migratsiya (`d0797ce4a3d8`) yaratilib tekshirildi.
  - Auth sxemalari (`UserCreate`, `UserUpdate`, `UserRead`, `TokenResponse`, `RefreshRequest`, `AccessTokenResponse`), `app/api/deps.py` (`OAuth2PasswordBearer`, `get_current_user`, `require_role`) va `/api/v1/auth/*` endpointlari yozildi.
  - `navbatgo_test` bazasi yaratildi, `tests/conftest.py` va `tests/test_auth.py` (5 ta majburiy + 5 ta qo‘shimcha test) yozilib o‘tkazildi.

## Hozirgi vazifa
- 1-kunning barcha 8 ta commit’i yakunlandi; Swagger `/docs` da qo‘lda “Authorize” tekshiruvi va `main` ga merge qilish kutilmoqda.

## Keyingi qadam
- `feature/day-01-setup-auth` branch’ini `main` ga merge qilish (foydalanuvchi tasdig‘i bilan).
- **2-kun (`feature/day-02-provider-working-hours`, 6 ta commit):** `ServiceProvider`, `Service`, `WorkingHours` modellari + migratsiyalari, `get_current_provider` (BR-17), profil/xizmatlar CRUD, `GET/PUT /provider/working-hours` (BR-16), `tests/test_provider.py`.

## Ma’lum muammolar / TODO
- Lokal `.env` dagi `JWT_SECRET_KEY` 21 bayt (`PyJWT` HS256 uchun kamida 32 bayt tavsiya qiladi) — production’da va xohlasangiz lokalda 32+ baytli tasodifiy kalit ishlatish maqsadga muvofiq.
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga qoldirildi.
