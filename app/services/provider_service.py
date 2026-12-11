"""Provider profili va xizmatlari bo‘yicha biznes logika servisi."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError
from app.models.provider import ServiceProvider
from app.models.user import User
from app.schemas.provider import ProviderCreate, ProviderUpdate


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
