"""Provider profili va xizmatlari bo‘yicha biznes logika servisi."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError
from app.models.provider import ServiceProvider
from app.models.service import Service
from app.models.user import User
from app.models.working_hours import WorkingHours
from app.schemas.provider import ProviderCreate, ProviderUpdate
from app.schemas.service import ServiceCreate, ServiceUpdate
from app.schemas.working_hours import WorkingHoursUpdate


def create_profile(db: Session, user: User, data: ProviderCreate) -> ServiceProvider:
    """Provider uchun yangi biznes profilini yaratadi (bitta foydalanuvchi — bitta profil)."""
    existing = db.scalar(select(ServiceProvider).where(ServiceProvider.user_id == user.id))
    if existing is not None:
        raise BusinessError("profile_exists", "Profil allaqachon mavjud.", 409)

    provider = ServiceProvider(
        user_id=user.id,
        business_name=data.business_name,
        category=data.category,
        description=data.description,
        address=data.address,
        phone_number=data.phone_number,
    )
    db.add(provider)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise BusinessError("profile_exists", "Profil allaqachon mavjud.", 409) from exc
    db.refresh(provider)
    return provider


def update_profile(
    db: Session,
    provider: ServiceProvider,
    data: ProviderUpdate,
) -> ServiceProvider:
    """Provider o‘z biznes profilini yangilaydi."""
    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(provider, field, value)
    db.commit()
    db.refresh(provider)
    return provider


def list_services(db: Session, provider: ServiceProvider) -> list[Service]:
    """Provider’ning barcha (faol va nofaol) o‘z xizmatlarini qaytaradi."""
    return list(
        db.scalars(
            select(Service)
            .where(Service.provider_id == provider.id)
            .order_by(Service.id.asc())
        ).all()
    )


def create_service(
    db: Session,
    provider: ServiceProvider,
    data: ServiceCreate,
) -> Service:
    """Provider uchun yangi xizmat qo‘shadi."""
    service = Service(
        provider_id=provider.id,
        name=data.name,
        description=data.description,
        price=data.price,
        duration_minutes=data.duration_minutes,
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


def _get_own_service(
    db: Session,
    provider: ServiceProvider,
    service_id: int,
) -> Service | None:
    """Egasi bo‘yicha SQL `WHERE` filtri bilan faqat o‘z xizmatini topadi (BR-2)."""
    return db.scalar(
        select(Service).where(
            Service.id == service_id,
            Service.provider_id == provider.id,
        )
    )


def update_service(
    db: Session,
    provider: ServiceProvider,
    service_id: int,
    data: ServiceUpdate,
) -> Service | None:
    """Provider o‘z xizmatini yangilaydi; begona yoki topilmasa `None` qaytaradi."""
    service = _get_own_service(db, provider, service_id)
    if service is None:
        return None

    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return service


def delete_service(
    db: Session,
    provider: ServiceProvider,
    service_id: int,
) -> bool:
    """Provider o‘z xizmatini o‘chiradi; navbati bo‘lsa `409 service_has_appointments` (BR-15)."""
    service = _get_own_service(db, provider, service_id)
    if service is None:
        return False

    db.delete(service)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise BusinessError(
            "service_has_appointments",
            "Navbati bor xizmatni o‘chirib bo‘lmaydi. Uni nofaol qiling.",
            409,
        ) from exc
    return True


def get_working_hours(db: Session, provider: ServiceProvider) -> list[WorkingHours]:
    """Provider’ning haftalik ish vaqtini dushanbadan yakshanbagacha tartibda qaytaradi."""
    return list(
        db.scalars(
            select(WorkingHours)
            .where(WorkingHours.provider_id == provider.id)
            .order_by(WorkingHours.weekday.asc())
        ).all()
    )


def upsert_working_hours(
    db: Session,
    provider: ServiceProvider,
    data: WorkingHoursUpdate,
) -> list[WorkingHours]:
    """Provider’ning 7 kunlik ish vaqtini bitta tranzaksiyada yaratadi yoki yangilaydi."""
    existing_by_day = {
        wh.weekday: wh
        for wh in db.scalars(
            select(WorkingHours).where(WorkingHours.provider_id == provider.id)
        ).all()
    }

    for day in sorted(data.days, key=lambda item: item.weekday):
        existing = existing_by_day.get(day.weekday)
        if existing is not None:
            existing.start_time = day.start_time
            existing.end_time = day.end_time
            existing.is_day_off = day.is_day_off
        else:
            db.add(
                WorkingHours(
                    provider_id=provider.id,
                    weekday=day.weekday,
                    start_time=day.start_time,
                    end_time=day.end_time,
                    is_day_off=day.is_day_off,
                )
            )

    db.commit()
    return get_working_hours(db, provider)
