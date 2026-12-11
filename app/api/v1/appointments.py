"""Mijoz navbatlari (`/api/v1/appointments`) endpointlari."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.core.database import get_db
from app.models.appointment import Appointment
from app.models.user import User, UserRole
from app.schemas.appointment import AppointmentCreate, AppointmentRead
from app.schemas.common import ErrorResponse
from app.services import booking_service

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=AppointmentRead,
    summary="Navbat band qilish",
    description=(
        "Faqat `client` rolidagi foydalanuvchi bo‘sh va kelajakdagi slotga faol xizmatni band qiladi. "
        "Race condition’ga qarshi `SELECT ... FOR UPDATE` va partial unique index ishlaydi (BR-1)."
    ),
    responses={
        400: {
            "model": ErrorResponse,
            "description": (
                "Biznes qoida buzildi (`service_inactive`, `slot_service_mismatch`, "
                "`slot_in_past`, `service_too_long`)."
            ),
        },
        401: {"description": "Avtorizatsiya talab qilinadi."},
        403: {"description": "Faqat mijoz (`client`) navbat band qila oladi."},
        404: {
            "model": ErrorResponse,
            "description": "Xizmat yoki vaqt sloti topilmadi (`slot_not_found`).",
        },
        409: {
            "model": ErrorResponse,
            "description": "Bu vaqt allaqachon band qilingan (`slot_not_available`).",
        },
    },
)
def create_appointment(
    data: AppointmentCreate,
    client: Annotated[User, Depends(require_role(UserRole.CLIENT))],
    db: Annotated[Session, Depends(get_db)],
) -> Appointment:
    """Mijoz uchun yangi navbat band qiladi."""
    appointment = booking_service.book(db, client, data)
    if appointment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Xizmat topilmadi.",
        )
    return appointment
