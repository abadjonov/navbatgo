# NavbatGo — loyiha progressi

- **Joriy kun:** 0 (tayyorgarlik tugadi, 1-kun hali boshlanmagan)
- **Joriy branch:** `main`
- **Reja:** 7 kunlik MVP rejasi (`PLAN.md`, 7 ta branch, 41 ta atomar commit)
- **Oxirgi yangilanish:** 2026-12-09

## Bajarilgan
- `.agent/` konfiguratsiyasi to‘liq yaratildi (14 ta rule, 11 ta skill, 6 ta reference, 2 ta context fayli).
- 7 kunlik `PLAN.md` (har kun alohida branch, 1 checkbox = 1 commit) yozildi va `.agent/rules/10-git-and-secrets.md` hamda `navbatgo-daily-plan` skill’i unga moslashtirildi.
- `.gitignore` FastAPI loyihasi qoidalariga moslashtirildi (`.env`, `.env.*`, `!.env.example`, `.venv/`, IDE, DB fayllari va `.agents/`), hamda `.gitignore`, `PLAN.md` va `.agent/` fayllari `main` branch’da commit va push qilindi.

## Hozirgi vazifa
- Yo‘q — foydalanuvchi buyrug‘i kutilmoqda.

## Keyingi qadam
- **1-kun (`feature/day-01-setup-auth`, 8 ta commit):** `requirements.txt`, `.env.example`, `core/` (`config`, `database`, `exceptions`, `time`), FastAPI + `/health`, Alembic, `User` modeli + migratsiya, `pwdlib[argon2]` + `PyJWT`, `/api/v1/auth/*` + `deps.py`, `conftest.py` + `test_auth.py`.
- Boshlash uchun `navbatgo-daily-plan` skill’i orqali avval 1-kun rejasini tuzib tasdiq olish kerak (`000-approval-gates.md`).

## Ma’lum muammolar / TODO
- Hooks (`hooks.json` va `scripts/guard_secrets.py`, `scripts/post_edit_ruff.py`) 2-bosqichga (1-kunda `.venv` va `ruff` o‘rnatilgandan keyinga) qoldirildi.
