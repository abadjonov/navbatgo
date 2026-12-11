"""Provider kabineti (`/api/v1/provider`) endpointlari."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_provider, require_role
from app.core.database import get_db
from app.models.provider import ServiceProvider
from app.models.user import User, UserRole
from app.schemas.provider import ProviderCreate, ProviderRead, ProviderUpdate
from app.services import provider_service

router = APIRouter(prefix="/provider", tags=["Provider"])


@router.post(
    "/profile",
    status_code=status.HTTP_201_CREATED,
    response_model=ProviderRead,
    summary="Provider profilini yaratish",
    description="Provider rolidagi foydalanuvchi uchun yagona biznes profilini yaratadi.",
    responses={
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
        409: {"description": "Profil allaqachon mavjud (`profile_exists`)."},
    },
)
def create_provider_profile(
    data: ProviderCreate,
    user: Annotated[User, Depends(require_role(UserRole.PROVIDER))],
    db: Annotated[Session, Depends(get_db)],
) -> ServiceProvider:
    """Yangi provider profilini yaratadi."""
    return provider_service.create_profile(db, user, data)


@router.get(
    "/profile",
    response_model=ProviderRead,
    summary="O‘z provider profilini ko‘rish",
    description="Joriy provider’ning biznes profilini qaytaradi (profil yo‘q bo‘lsa `400 profile_required`).",
    responses={
        400: {"description": "Avval provider profilini yarating (`profile_required`)."},
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
    },
)
def get_provider_profile(
    provider: Annotated[ServiceProvider, Depends(get_current_provider)],
) -> ServiceProvider:
    """Joriy provider profilini qaytaradi."""
    return provider


@router.patch(
    "/profile",
    response_model=ProviderRead,
    summary="Provider profilini tahrirlash",
    description="Joriy provider’ning biznes profili maydonlarini qisman yangilaydi.",
    responses={
        400: {"description": "Avval provider profilini yarating (`profile_required`)."},
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
    },
)
def update_provider_profile(
    data: ProviderUpdate,
    provider: Annotated[ServiceProvider, Depends(get_current_provider)],
    db: Annotated[Session, Depends(get_db)],
) -> ServiceProvider:
    """Joriy provider profilini yangilaydi."""
    return provider_service.update_profile(db, provider, data)
