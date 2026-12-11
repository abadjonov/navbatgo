"""NavbatGo FastAPI ilovasining kirish nuqtasi."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.appointments import router as appointments_router
from app.api.v1.auth import router as auth_router
from app.api.v1.catalog import router as catalog_router
from app.api.v1.provider import router as provider_router
from app.api.v1.telegram import router as telegram_router
from app.core.config import settings
from app.core.exceptions import BusinessError

app = FastAPI(
    title=settings.APP_NAME,
    description="NavbatGo — online navbat olish tizimi REST API.",
    version="1.0.0",
    debug=settings.DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(BusinessError)
async def business_error_handler(request: Request, exc: BusinessError) -> JSONResponse:
    """Servis qatlamidan tashlangan biznes xatolarini yagona JSON formatida qaytaradi."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "code": exc.code},
    )


app.include_router(auth_router, prefix="/api/v1")
app.include_router(provider_router, prefix="/api/v1")
app.include_router(catalog_router, prefix="/api/v1")
app.include_router(appointments_router, prefix="/api/v1")
app.include_router(telegram_router, prefix="/api/v1")


@app.get(
    "/health",
    summary="Server holatini tekshirish",
    description="Ilova ishlayotganini tekshirish uchun xizmat endpointi.",
)
def health_check() -> dict[str, str]:
    """Server ishlayotganini tasdiqlovchi javob qaytaradi."""
    return {"status": "ok"}
