"""Provider kabineti (`/api/v1/provider`) endpointlari."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_provider, require_role
from app.core.database import get_db
from app.models.provider import ServiceProvider
from app.models.service import Service
from app.models.user import User, UserRole
from app.models.working_hours import WorkingHours
from app.schemas.provider import ProviderCreate, ProviderRead, ProviderUpdate
from app.schemas.service import ServiceCreate, ServiceRead, ServiceUpdate
from app.schemas.working_hours import WorkingHoursRead, WorkingHoursUpdate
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


@router.get(
    "/services",
    response_model=list[ServiceRead],
    summary="O‘z xizmatlari ro‘yxati",
    description="Joriy provider’ning barcha (faol va nofaol) xizmatlarini qaytaradi.",
    responses={
        400: {"description": "Avval provider profilini yarating (`profile_required`)."},
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
    },
)
def list_provider_services(
    provider: Annotated[ServiceProvider, Depends(get_current_provider)],
    db: Annotated[Session, Depends(get_db)],
) -> list[Service]:
    """Provider’ning barcha xizmatlarini qaytaradi."""
    return provider_service.list_services(db, provider)


@router.post(
    "/services",
    status_code=status.HTTP_201_CREATED,
    response_model=ServiceRead,
    summary="Yangi xizmat qo‘shish",
    description="Joriy provider uchun yangi xizmat turini yaratadi.",
    responses={
        400: {"description": "Avval provider profilini yarating (`profile_required`)."},
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
    },
)
def create_provider_service(
    data: ServiceCreate,
    provider: Annotated[ServiceProvider, Depends(get_current_provider)],
    db: Annotated[Session, Depends(get_db)],
) -> Service:
    """Provider uchun yangi xizmat yaratadi."""
    return provider_service.create_service(db, provider, data)


@router.patch(
    "/services/{service_id}",
    response_model=ServiceRead,
    summary="Xizmatni tahrirlash",
    description="Faqat o‘z xizmatini tahrirlaydi; begona yoki topilmagan xizmat uchun `404` qaytaradi.",
    responses={
        400: {"description": "Avval provider profilini yarating (`profile_required`)."},
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
        404: {"description": "Xizmat topilmadi."},
    },
)
def update_provider_service(
    service_id: int,
    data: ServiceUpdate,
    provider: Annotated[ServiceProvider, Depends(get_current_provider)],
    db: Annotated[Session, Depends(get_db)],
) -> Service:
    """Provider’ning o‘z xizmatini yangilaydi."""
    service = provider_service.update_service(db, provider, service_id, data)
    if service is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Xizmat topilmadi.",
        )
    return service


@router.delete(
    "/services/{service_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Xizmatni o‘chirish",
    description="O‘z xizmatini o‘chiradi. Navbati bor xizmat o‘chirilmaydi (`409 service_has_appointments`).",
    responses={
        400: {"description": "Avval provider profilini yarating (`profile_required`)."},
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
        404: {"description": "Xizmat topilmadi."},
        409: {"description": "Navbati bor xizmatni o‘chirib bo‘lmaydi (`service_has_appointments`)."},
    },
)
def delete_provider_service(
    service_id: int,
    provider: Annotated[ServiceProvider, Depends(get_current_provider)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    """Provider’ning o‘z xizmatini o‘chiradi."""
    deleted = provider_service.delete_service(db, provider, service_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Xizmat topilmadi.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/working-hours",
    response_model=list[WorkingHoursRead],
    summary="Haftalik ish vaqtini ko‘rish",
    description="Joriy provider’ning haftalik (0=Dushanba … 6=Yakshanba) ish vaqtini qaytaradi.",
    responses={
        400: {"description": "Avval provider profilini yarating (`profile_required`)."},
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
    },
)
def get_provider_working_hours(
    provider: Annotated[ServiceProvider, Depends(get_current_provider)],
    db: Annotated[Session, Depends(get_db)],
) -> list[WorkingHours]:
    """Provider’ning haftalik ish vaqtini qaytaradi."""
    return provider_service.get_working_hours(db, provider)


@router.put(
    "/working-hours",
    response_model=list[WorkingHoursRead],
    summary="Haftalik ish vaqtini saqlash",
    description="Butun haftaning 7 kuni (0..6) uchun ish vaqtini bir so‘rovda yaratadi yoki yangilaydi.",
    responses={
        400: {"description": "Avval provider profilini yarating (`profile_required`)."},
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat provider roli uchun ruxsat etiladi."},
        422: {"description": "7 kunlik ish vaqti validatsiyasidan o‘tmadi (BR-16)."},
    },
)
def put_provider_working_hours(
    data: WorkingHoursUpdate,
    provider: Annotated[ServiceProvider, Depends(get_current_provider)],
    db: Annotated[Session, Depends(get_db)],
) -> list[WorkingHours]:
    """Provider’ning 7 kunlik ish vaqtini saqlaydi."""
    return provider_service.upsert_working_hours(db, provider, data)
