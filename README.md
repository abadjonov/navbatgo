# NavbatGo — Online Navbat Olish Tizimi (Backend API + Telegram Bot)

**NavbatGo** — sartaroshxona, ta’mirlash ustaxonasi, xususiy repetitorlar va boshqa xizmat ko‘rsatuvchilar uchun online navbat olish tizimining **backend REST API** va **Telegram bot** qismi.

API kelajakda istalgan frontend (React, Vue, mobil ilova) bemalol ulanishi uchun toza REST dizayni, yagona sahifalash (`Page[T]`), yagona biznes xato formati (`{"detail", "code"}`), CORS va to‘liq Swagger/OpenAPI hujjatlari bilan qurilgan.

## 3 ta asosiy tamoyil

1. **Bitta vaqt — bitta mijoz (BR-1):** Race condition’ga qarshi 2 qavatli himoya — tranzaksiyada `SELECT ... FOR UPDATE` qatori qulfi va PostgreSQL darajasida partial unique index (`uq_active_appointment_per_slot`).
2. **Har kim faqat o‘zinikini boshqaradi (BR-2, BR-3):** Har bir so‘rov SQL `WHERE` darajasida egasi (`provider_id` / `client_id`) bo‘yicha filtrlanadi; begona resursga `403` emas, xavfsiz `404` qaytariladi.
3. **Hech narsa izsiz yo‘qolmaydi (BR-5, BR-12):** Bekor qilingan navbatlar `DELETE` qilinmaydi (tarixda `cancelled_by`, `cancel_reason`, `cancelled_at` bilan saqlanadi), xizmat nomi va narxi esa band qilish paytida navbatga nusxalanadi.

---

## Jonli havolalar (Production)

| Xizmat | Havola |
| --- | --- |
| **API Base URL** | https://navbatgo.onrender.com |
| **Swagger UI** | https://navbatgo.onrender.com/docs |
| **ReDoc** | https://navbatgo.onrender.com/redoc |
| **Health Check** | https://navbatgo.onrender.com/health |
| **Telegram Bot** | [@navbatGouzzbot](https://t.me/navbatGouzzbot) |
| **GitHub Repository** | https://github.com/abadjonov/navbatgo |

> *Eslatma:* Render’ning bepul tarifida Web Service 15 daqiqa so‘rovsiz tursa uxlab qolishi mumkin — birinchi so‘rovda uyg‘onishi ~30–50 soniya vaqt oladi.

---

## Texnologiyalar

| Texnologiya | Maqsad |
| --- | --- |
| **Python 3.12** | Asosiy dasturlash tili (`3.11+` qo‘llab-quvvatlanadi) |
| **FastAPI** | REST API, `Depends` zanjiri, `BackgroundTasks`, OpenAPI / Swagger |
| **PostgreSQL 17** | Asosiy va alohida test ma’lumotlar bazasi |
| **SQLAlchemy 2.0 (sync)** | Zamonaviy ORM (`DeclarativeBase`, `Mapped`, `mapped_column`, `select()`) |
| **Alembic** | Ma’lumotlar bazasi migratsiyalari (5 ta versiyali migratsiya) |
| **Pydantic v2 + pydantic-settings** | Request/Response sxemalari va `.env` konfiguratsiyasi |
| **PyJWT + pwdlib[argon2]** | JWT `access`/`refresh` tokenlar va Argon2 parol hash |
| **aiogram 3 + httpx** | Alohida jarayonda ishlovchi Telegram bot va T1–T4 xabarnomalar |
| **Gunicorn + Uvicorn** | Production ASGI server (`UvicornWorker`) |
| **pytest + ruff** | 103 ta avtomatik test (32/32 majburiy §19 holat) va linter |

---

## Loyiha tuzilmasi

```text
navbatgo/
├── app/
│   ├── main.py                 # FastAPI app, OpenAPI tags, CORS, BusinessError handler, /health
│   ├── core/
│   │   ├── config.py           # pydantic-settings + Render DATABASE_URL normallashtiruvi
│   │   ├── database.py         # sync Engine, SessionLocal, Base, get_db
│   │   ├── security.py         # Argon2 parol hash, JWT access/refresh tokenlar
│   │   ├── exceptions.py       # BusinessError(code, message, status_code)
│   │   └── time.py             # Timezone-aware get_utc_now(), get_timezone()
│   ├── models/                 # User, ServiceProvider, Service, WorkingHours, TimeSlot, Appointment
│   ├── schemas/                # Kirish/chiqish Pydantic v2 sxemalari, Page[T], ErrorResponse
│   ├── api/
│   │   ├── deps.py             # get_current_user -> require_role -> get_current_provider
│   │   └── v1/                 # auth, provider, catalog, appointments, telegram
│   ├── services/               # provider_service, slot_service, booking_service
│   ├── notifications/          # messages.py (T1–T4 shablonlar), telegram.py (httpx + SessionLocal)
│   └── jobs/
│       └── send_reminders.py   # T4 eslatmalar cron skripti
├── alembic/
│   ├── env.py
│   └── versions/               # 5 ta migratsiya (jumladan partial unique index)
├── bot/
│   ├── api_client.py           # Mustaqil BotSettings + backend HTTP klient (DB’ga ulanmaydi)
│   ├── handlers.py             # /start <token> deep-link handler
│   └── main.py                 # aiogram 3 polling kirish nuqtasi
├── tests/                      # conftest.py + 6 ta test moduli (103 ta test)
├── alembic.ini
├── requirements.txt
└── .env.example
```

---

## Lokal ishga tushirish

### 1. Repozitoriyni klonlash va virtual muhit yaratish

**Windows (PowerShell):**

```powershell
git clone https://github.com/abadjonov/navbatgo.git
cd navbatgo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
git clone https://github.com/abadjonov/navbatgo.git
cd navbatgo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 2. Ma’lumotlar bazalarini yaratish va `.env` ni to‘ldirish

PostgreSQL’da asosiy va alohida test bazasini yarating:

```bash
createdb navbatgo
createdb navbatgo_test
```

`.env` faylidagi `DATABASE_URL`, `TEST_DATABASE_URL`, `JWT_SECRET_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME` va `BOT_API_SECRET` qiymatlarini o‘zingiznikiga moslang. Kuchli tasodifiy kalit yaratish:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. Migratsiyalarni qo‘llash va servislarni ishga tushirish

```bash
# 1. Barcha jadvallar va indekslarni Alembic orqali yaratish
alembic upgrade head

# 2. FastAPI serverni ishga tushirish (Swagger: http://localhost:8000/docs)
uvicorn app.main:app --reload

# 3. Telegram botni alohida terminalda ishga tushirish
python -m bot.main

# 4. Eslatmalar (T4) skriptini qo‘lda tekshirish
python -m app.jobs.send_reminders
```

---

## `.env` o‘zgaruvchilari

Barcha o‘zgaruvchilarning namunaviy shabloni [`.env.example`](.env.example) faylida berilgan (haqiqiy `.env` `.gitignore` da saqlanadi).

| Kalit | Default / Namuna | Tavsif |
| --- | --- | --- |
| `APP_NAME` | `NavbatGo` | Ilova va Swagger sarlavhasi |
| `DEBUG` | `false` *(lokalda `true`)* | Production’da har doim `false` |
| `TIMEZONE` | `Asia/Tashkent` | Slot generatsiyasi va xabarlar vaqt mintaqasi (`+05:00`) |
| `DATABASE_URL` | `postgresql+psycopg://...` | Asosiy PostgreSQL URL (`postgres://` ham avtomatik moslashtiriladi) |
| `TEST_DATABASE_URL` | `postgresql+psycopg://.../navbatgo_test` | Faqat `pytest` uchun alohida test bazasi |
| `JWT_SECRET_KEY` | *(32+ bayt tasodifiy)* | JWT tokenlarni imzolash maxfiy kaliti |
| `JWT_ALGORITHM` | `HS256` | JWT imzolash algoritmi |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Access token amal qilish muddati (daqiqa) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh token amal qilish muddati (kun) |
| `CORS_ORIGINS` | `http://localhost:3000,http://localhost:5173` | Vergul bilan ajratilgan ruxsat etilgan frontend domenlari |
| `TELEGRAM_BOT_TOKEN` | `123456:ABC...` | BotFather’dan olingan bot tokeni |
| `TELEGRAM_BOT_USERNAME` | `navbatGouzzbot` | Bot username’i (`@` siz, deep-link uchun) |
| `BOT_API_SECRET` | *(32+ bayt tasodifiy)* | Bot ↔ Backend (`X-Bot-Secret`) va Telegram webhook (`secret_token`) maxfiy kaliti |
| `BACKEND_API_URL` | `http://localhost:8000/api/v1` | Polling bot ulanadigan backend API manzili |
| `TELEGRAM_WEBHOOK_URL` | *(ixtiyoriy, bo‘sh)* | Webhook rejimi uchun to‘liq HTTPS URL (`https://<domen>/api/v1/telegram/webhook`) |
| `REMINDER_MINUTES_BEFORE` | `120` | T4 eslatma yuborish oynasi (uchrashuvdan necha daqiqa oldin) |

---

## Asosiy API endpointlar

Barcha biznes endpointlari `/api/v1` prefiksi ostida joylashgan. To‘liq kirish/chiqish namunalari va xato modellari Swagger’da: **https://navbatgo.onrender.com/docs**.

### Auth (`tags=["Auth"]`)

| Method | Endpoint | Ruxsat | Tavsif |
| --- | --- | --- | --- |
| `POST` | `/api/v1/auth/register` | Hamma | Ro‘yxatdan o‘tish (`role`: `client` yoki `provider`) |
| `POST` | `/api/v1/auth/login` | Hamma | OAuth2 form-data (`username`=email, `password`) → JWT tokenlar |
| `POST` | `/api/v1/auth/refresh` | Hamma | Yaroqli `refresh_token` orqali yangi `access_token` |
| `GET` | `/api/v1/auth/me` | Login qilgan | Joriy foydalanuvchi profili (`telegram_linked` bilan) |
| `PATCH` | `/api/v1/auth/me` | Login qilgan | Faqat `full_name` va `phone_number` ni yangilash |

### Provider kabineti (`tags=["Provider"]`, faqat `provider`)

| Method | Endpoint | Tavsif |
| --- | --- | --- |
| `POST` / `GET` / `PATCH` | `/api/v1/provider/profile` | Biznes profilini yaratish (1 marta), ko‘rish, tahrirlash |
| `GET` / `POST` | `/api/v1/provider/services` | O‘z xizmatlari ro‘yxati va yangi xizmat qo‘shish |
| `PATCH` / `DELETE` | `/api/v1/provider/services/{service_id}` | Xizmatni tahrirlash yoki o‘chirish (navbati bo‘lsa `409`, BR-15) |
| `GET` / `PUT` | `/api/v1/provider/working-hours` | 7 kunlik haftalik ish vaqtini ko‘rish va saqlash (BR-16) |
| `GET` / `POST` | `/api/v1/provider/slots` | O‘z slotlari (`?date_from=&date_to=&status=`) va qo‘lda yaratish (BR-13) |
| `POST` | `/api/v1/provider/slots/generate` | Ish vaqti asosida idempotent slotlar generatsiyasi (≤ 30 kun) |
| `PATCH` / `DELETE` | `/api/v1/provider/slots/{slot_id}` | Bloklash/ochish va o‘chirish (`booked` → `409`, BR-14) |
| `GET` | `/api/v1/provider/appointments` | O‘z navbatlari (`?status=&date=&page=&size=`, BR-2) |
| `POST` | `/api/v1/provider/appointments/{id}/confirm` | `pending` → `confirmed` tasdiqlash + T2 xabarnoma |
| `POST` | `/api/v1/provider/appointments/{id}/cancel` | Majburiy sabab (`reason`, 3–500 belgi) bilan bekor qilish + T3 |

### Ochiq katalog (`tags=["Catalog"]`, hamma)

| Method | Endpoint | Tavsif |
| --- | --- | --- |
| `GET` | `/api/v1/providers` | Faol provider’lar (`?category=&search=&page=&size=`) |
| `GET` | `/api/v1/providers/{provider_id}` | Faol provider tafsilotlari |
| `GET` | `/api/v1/providers/{provider_id}/services` | Faqat faol (`is_active=True`) xizmatlar |
| `GET` | `/api/v1/providers/{provider_id}/slots` | Faqat bo‘sh va kelajakdagi slotlar (`?date=&service_id=`, BR-4, BR-8) |

### Mijoz navbatlari (`tags=["Appointments"]`, faqat `client`)

| Method | Endpoint | Tavsif |
| --- | --- | --- |
| `POST` | `/api/v1/appointments` | Navbat band qilish (`FOR UPDATE` + partial index, BR-1) + T1 |
| `GET` | `/api/v1/appointments/my` | O‘z navbatlari tarixi (`?status=&page=&size=`, BR-3, BR-5) |
| `GET` | `/api/v1/appointments/{id}` | Bitta o‘z navbati (begona → `404`) |
| `POST` | `/api/v1/appointments/{id}/cancel` | Ixtiyoriy sabab bilan bekor qilish (slot ozod bo‘ladi, BR-10) + T3 |

### Telegram va tizim endpointlari (`tags=["Telegram"]`)

| Method | Endpoint | Ruxsat | Tavsif |
| --- | --- | --- | --- |
| `POST` | `/api/v1/telegram/link` | Login qilgan | Bir martalik token va `t.me/navbatGouzzbot?start=<token>` havolasi |
| `POST` | `/api/v1/telegram/confirm` | Faqat bot (`X-Bot-Secret`) | `telegram_chat_id` ni bog‘lash va tokenni tozalash (polling rejimi) |
| `POST` | `/api/v1/telegram/webhook` | Faqat Telegram (`X-Telegram-Bot-Api-Secret-Token`) | `/start <token>` ni to‘g‘ridan-to‘g‘ri backend’da qayta ishlash (webhook rejimi) |
| `GET` | `/health` | Hamma | Server holatini tekshirish (`{"status": "ok"}`) |

### Yagona Pagination va Biznes Xato Formati

- **Pagination (`Page[T]`):** `{"items": [...], "total": 42, "page": 1, "size": 20, "pages": 3}`
- **Biznes xatolar (`BusinessError` → `ErrorResponse`):** `{"detail": "Bu vaqt allaqachon band qilingan.", "code": "slot_not_available"}`

---

## Database dizayni (ER diagramma) va Navbat status mashinasi

### ER diagramma (6 ta model)

```mermaid
erDiagram
    USER ||--o| SERVICE_PROVIDER : "provider profili"
    USER ||--o{ APPOINTMENT : "mijoz sifatida"
    SERVICE_PROVIDER ||--o{ SERVICE : "xizmatlari"
    SERVICE_PROVIDER ||--o{ WORKING_HOURS : "ish vaqti"
    SERVICE_PROVIDER ||--o{ TIME_SLOT : "vaqt slotlari"
    SERVICE_PROVIDER ||--o{ APPOINTMENT : "navbatlari"
    SERVICE ||--o{ APPOINTMENT : "qaysi xizmat"
    TIME_SLOT ||--o{ APPOINTMENT : "qaysi slot (tarix bilan)"

    USER {
        int id PK
        string email UK
        string hashed_password
        string full_name
        string phone_number
        string role "client | provider"
        bool is_active
        bigint telegram_chat_id UK
        string telegram_link_token UK
        timestamptz created_at
    }

    SERVICE_PROVIDER {
        int id PK
        int user_id FK, UK
        string business_name
        string category "barbershop | repair | tutor | other"
        text description
        string address
        string phone_number
        bool is_active
        timestamptz created_at
    }

    SERVICE {
        int id PK
        int provider_id FK
        string name
        text description
        int price "so'mda, >= 0"
        int duration_minutes "5..480"
        bool is_active
        timestamptz created_at
    }

    WORKING_HOURS {
        int id PK
        int provider_id FK
        smallint weekday "0=Dushanba .. 6=Yakshanba"
        time start_time
        time end_time
        bool is_day_off
    }

    TIME_SLOT {
        int id PK
        int provider_id FK
        timestamptz start_at
        timestamptz end_at
        string status "available | booked | blocked"
        timestamptz created_at
    }

    APPOINTMENT {
        int id PK
        int client_id FK
        int provider_id FK
        int service_id FK
        int time_slot_id FK
        string service_name "nusxa (BR-12)"
        int price "nusxa (BR-12)"
        string status "pending | confirmed | cancelled | completed"
        text note
        string cancelled_by "client | provider"
        text cancel_reason
        bool reminder_sent
        timestamptz created_at
        timestamptz confirmed_at
        timestamptz cancelled_at
    }
```

**DB darajasidagi asosiy kafolat (`appointments` jadvali):**

```sql
CREATE UNIQUE INDEX uq_active_appointment_per_slot
ON appointments (time_slot_id)
WHERE status IN ('pending', 'confirmed');
```

### Navbat status mashinasi (`ALLOWED_TRANSITIONS`, BR-11)

```mermaid
stateDiagram-v2
    [*] --> pending: Mijoz band qildi
    pending --> confirmed: Provider tasdiqladi
    pending --> cancelled: Mijoz yoki provider bekor qildi
    confirmed --> cancelled: Mijoz yoki provider bekor qildi
    confirmed --> completed: Uchrashuv yakunlandi
    cancelled --> [*]
    completed --> [*]
```

---

## Telegram bot arxitekturasi va T1–T4 xabarnomalar

```mermaid
flowchart LR
    U["Foydalanuvchi"] -- "1. POST /api/v1/telegram/link" --> API["FastAPI Backend"]
    API -- "2. t.me/navbatGouzzbot?start=TOKEN" --> U
    U -- "3. /start TOKEN" --> BOT["aiogram 3 Bot (alohida jarayon)"]
    BOT -- "4. POST /api/v1/telegram/confirm + X-Bot-Secret" --> API
    API -- "5. telegram_chat_id saqlanadi" --> DB[("PostgreSQL")]
    API -- "6. T1-T3 (BackgroundTasks + httpx)" --> TG["Telegram Bot API"]
    CRON["Cron: python -m app.jobs.send_reminders"] -- "7. T4 Eslatma" --> TG
```

- **T1 (Yangi navbat):** Band qilish `commit()` dan keyin provider’ga `BackgroundTasks` orqali yuboriladi.
- **T2 (Tasdiqlandi):** Provider tasdiqlaganda mijozga yuboriladi.
- **T3 (Bekor qilindi):** Mijoz bekor qilsa provider’ga, provider bekor qilsa sababi bilan mijozga yuboriladi.
- **T4 (Eslatma):** `python -m app.jobs.send_reminders` har 5 daqiqada cron orqali ishlab, faqat `confirmed` va `reminder_sent=False` bo‘lgan yaqinlashayotgan navbatlarga 1 marta eslatma yuboradi.
- **Izolyatsiya:** `bot/` jarayoni ma’lumotlar bazasiga va `app/` modullariga to‘g‘ridan-to‘g‘ri ulanmaydi — faqat REST API va `X-Bot-Secret` orqali ishlaydi.

---

## Testlash va kod sifati

Testlar alohida PostgreSQL bazasida (`TEST_DATABASE_URL`) ishlaydi, `get_db` dependency’si `app.dependency_overrides` bilan almashtiriladi va Telegram API `monkeypatch` bilan mock qilinadi.

```bash
# Linter tekshiruvi
ruff check .

# Barcha 103 ta avtomatik test (32/32 majburiy spetsifikatsiya holati + ruxsatlar matritsasi + N+1)
pytest -v
```

Test modullari:
- `tests/test_auth.py` — ro‘yxatdan o‘tish, `role="admin"` (`422`), login/refresh, `PATCH /me`
- `tests/test_provider.py` — profil (1 marta), BR-17 (`profile_required`), xizmatlar CRUD, BR-16 ish vaqti
- `tests/test_slots.py` — qo‘lda slot, kesishish (BR-13), `booked` slot (BR-14), idempotent generatsiya, ochiq katalog (BR-4, BR-8)
- `tests/test_booking.py` — band qilish, BR-1/4/5/6/7/8/9/10/11/12/15, qayta band qilish (partial index), N+1 SQL hisoblagich testi
- `tests/test_permissions.py` — 401/403/404 ruxsatlar matritsasi va BR-2/BR-3 egasi izolyatsiyasi
- `tests/test_telegram.py` — bog‘lash, `X-Bot-Secret`, Telegram xatosiga chidamlilik, T1–T4, `BotSettings` va Render URL normallashtiruvi

---

## Production Deployment (Render)

- **PostgreSQL:** Render Managed PostgreSQL (`Internal Database URL`, `config.py` `postgres://` → `postgresql+psycopg://` ni avtomatik moslashtiradi).
- **Web Service:**
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `alembic upgrade head && gunicorn app.main:app -k uvicorn.workers.UvicornWorker -w 2 -b 0.0.0.0:$PORT`
  - `DEBUG=false`, `PYTHON_VERSION=3.12.13`, kuchli `JWT_SECRET_KEY` va `BOT_API_SECRET`.
- **Telegram bot (2 rejimdan biri):**
  - **Webhook rejimi (bepul Web Service’da alohida worker’siz):** Web Service’da `TELEGRAM_WEBHOOK_URL=https://navbatgo.onrender.com/api/v1/telegram/webhook` o‘rnatiladi; ilova ishga tushganda `setWebhook` avtomatik ro‘yxatdan o‘tkaziladi va `/start <token>` so‘rovlarini `POST /api/v1/telegram/webhook` qabul qiladi.
  - **Polling rejimi (alohida Background Worker):** `python -m bot.main` (`TELEGRAM_BOT_TOKEN`, `BOT_API_SECRET`, `BACKEND_API_URL=https://navbatgo.onrender.com/api/v1`). *(Agar avval webhook yoqilgan bo‘lsa, polling’ga qaytishda `deleteWebhook` chaqiriladi.)*
- **Cron Job (T4 eslatmalar):** Schedule `*/5 * * * *`, Command `python -m app.jobs.send_reminders`.

---

## Duch kelgan asosiy texnik muammolar va yechimlar

1. **Race condition (BR-1) va tarix (BR-5) muvozanati:** Oddiy `UNIQUE(time_slot_id)` qo‘yilsa, bekor qilingan slotni boshqa mijoz qayta band qila olmas edi. Yechim — `SELECT ... FOR UPDATE` qatori qulfi + PostgreSQL partial unique index (`WHERE status IN ('pending', 'confirmed')`).
2. **Windows’da `ZoneInfo("Asia/Tashkent")` va timezone siljishi:** Windows tizimida IANA timezone bazasi sukut bo‘yicha yo‘qligi uchun `tzdata` qo‘shildi, barcha `DateTime` ustunlari `timestamptz` qilindi va naive datetime’lar `422` bilan rad etildi.
3. **Python 3.11.0 da `aiogram 3.34` + `pydantic 2.14` (`FailFast`) moslik xatosi:** CPython 3.11.0 dagi `typing._deduplicate` xatosini bartaraf etish uchun muhit `Python 3.12.13` ga ko‘chirildi va Render’da `PYTHON_VERSION=3.12.13` mustahkamlandi.
4. **Render `DATABASE_URL` va Bot Worker izolyatsiyasi:** Render bergan `postgres://` URL’ni `config.py` da `@field_validator` orqali `postgresql+psycopg://` ga avtomatik o‘tkazdik; `bot/` jarayoni esa `BotSettings` orqali `app/` dan to‘liq ajratildi, shuning uchun bot DB va JWT o‘zgaruvchilarisiz mustaqil ishlaydi.
