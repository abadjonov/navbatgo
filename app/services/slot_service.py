"""Vaqt slotlarini boshqarish (qo‘lda CRUD, kesishish BR-13, BR-14) servisi."""

from datetime import date, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError
from app.core.time import get_timezone, get_utc_now
from app.models.provider import ServiceProvider
from app.models.time_slot import SlotStatus, TimeSlot
from app.schemas.time_slot import TimeSlotCreate, TimeSlotUpdate


def list_provider_slots(
    db: Session,
    provider: ServiceProvider,
    date_from: date | None = None,
    date_to: date | None = None,
    slot_status: SlotStatus | None = None,
) -> list[TimeSlot]:
    """Provider’ning o‘z slotlarini sana oralig‘i va status bo‘yicha filtrlab qaytaradi."""
    tz = get_timezone()
    stmt = select(TimeSlot).where(TimeSlot.provider_id == provider.id)

    if date_from is not None:
        start_bound = datetime.combine(date_from, time.min, tzinfo=tz)
        stmt = stmt.where(TimeSlot.start_at >= start_bound)
    if date_to is not None:
        end_bound = datetime.combine(date_to + timedelta(days=1), time.min, tzinfo=tz)
        stmt = stmt.where(TimeSlot.start_at < end_bound)
    if slot_status is not None:
        stmt = stmt.where(TimeSlot.status == slot_status)

    stmt = stmt.order_by(TimeSlot.start_at.asc())
    return list(db.scalars(stmt).all())


def create_slot(
    db: Session,
    provider: ServiceProvider,
    data: TimeSlotCreate,
) -> TimeSlot:
    """Bitta kelajakdagi slotni kesishish tekshiruvi (BR-13) bilan qo‘lda yaratadi."""
    if data.start_at <= get_utc_now():
        raise BusinessError(
            "slot_in_past",
            "O‘tgan vaqtga slot yaratib bo‘lmaydi.",
            400,
        )

    overlapping_id = db.scalar(
        select(TimeSlot.id).where(
            TimeSlot.provider_id == provider.id,
            TimeSlot.start_at < data.end_at,
            TimeSlot.end_at > data.start_at,
        )
    )
    if overlapping_id is not None:
        raise BusinessError(
            "slot_overlap",
            "Bu vaqt mavjud slot bilan kesishadi.",
            409,
        )

    slot = TimeSlot(
        provider_id=provider.id,
        start_at=data.start_at,
        end_at=data.end_at,
        status=SlotStatus.AVAILABLE,
    )
    db.add(slot)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise BusinessError(
            "slot_overlap",
            "Bu vaqt mavjud slot bilan kesishadi.",
            409,
        ) from exc
    db.refresh(slot)
    return slot


def _get_own_slot(
    db: Session,
    provider: ServiceProvider,
    slot_id: int,
) -> TimeSlot | None:
    """Egasi bo‘yicha SQL `WHERE` filtri bilan faqat o‘z slotini topadi (BR-2)."""
    return db.scalar(
        select(TimeSlot).where(
            TimeSlot.id == slot_id,
            TimeSlot.provider_id == provider.id,
        )
    )


def update_slot_status(
    db: Session,
    provider: ServiceProvider,
    slot_id: int,
    data: TimeSlotUpdate,
) -> TimeSlot | None:
    """Slotni bloklaydi yoki blokdan chiqaradi; `booked` slot o‘zgartirilmaydi (BR-14)."""
    slot = _get_own_slot(db, provider, slot_id)
    if slot is None:
        return None

    if slot.status == SlotStatus.BOOKED:
        raise BusinessError(
            "slot_booked",
            "Band qilingan slotni o‘zgartirib bo‘lmaydi.",
            409,
        )

    slot.status = data.status
    db.commit()
    db.refresh(slot)
    return slot


def delete_slot(
    db: Session,
    provider: ServiceProvider,
    slot_id: int,
) -> bool:
    """Provider’ning o‘z slotini o‘chiradi; `booked` yoki navbati bor slot o‘chirilmaydi (BR-14)."""
    slot = _get_own_slot(db, provider, slot_id)
    if slot is None:
        return False

    if slot.status == SlotStatus.BOOKED:
        raise BusinessError(
            "slot_booked",
            "Band qilingan slotni o‘zgartirib bo‘lmaydi.",
            409,
        )

    db.delete(slot)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise BusinessError(
            "slot_booked",
            "Band qilingan yoki navbat tarixiga ega slotni o‘chirib bo‘lmaydi.",
            409,
        ) from exc
    return True
