from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models.entities import AdminUser
from backend.app.schemas.contracts import (
    BookingSlotCreateDTO,
    BookingSlotResponseDTO,
    ProblemDetail,
)
from backend.app.services.auth_service import get_current_admin
from backend.app.services.booking_service import BookingService

router = APIRouter(prefix="/bookings", tags=["Venue Slot Reservations (Admin)"])


@router.post(
    "",
    response_model=BookingSlotResponseDTO,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"model": ProblemDetail}, 409: {"model": ProblemDetail}},
    summary="Lock a Venue Date & Slot (Admin Concierge Only)",
)
async def create_booking_slot(
    payload: BookingSlotCreateDTO,
    current_admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Reserves a venue slot (morning, evening, or full_day) with conflict checking."""
    return await BookingService.create_booking_slot(db, payload)


@router.delete(
    "/{booking_id}",
    response_model=BookingSlotResponseDTO,
    responses={404: {"model": ProblemDetail}},
    summary="Release a Locked Venue Slot (Admin Concierge Only)",
)
async def release_booking_slot(
    booking_id: int = Path(..., ge=1, description="Positive booking slot ID"),
    current_admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Releases a locked booking slot so the date becomes available again."""
    released = await BookingService.release_booking_slot(db, booking_id)
    if not released:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking slot not found.",
        )
    return released
