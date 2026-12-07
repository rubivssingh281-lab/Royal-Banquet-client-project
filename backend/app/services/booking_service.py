from __future__ import annotations

from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.entities import BookingAvailability, Venue
from backend.app.schemas.contracts import BookingSlotCreateDTO


class BookingService:
    """Manages venue date/slot reservations with conflict-safe locking."""

    @staticmethod
    async def create_booking_slot(
        db: AsyncSession,
        payload: BookingSlotCreateDTO,
    ) -> BookingAvailability:
        """Locks a venue date/slot after verifying the venue exists and no conflicting lock is active."""
        venue_res = await db.execute(
            select(Venue).where(Venue.id == payload.venue_id, Venue.is_active == True)
        )
        venue = venue_res.scalars().first()
        if not venue:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target venue not found or inactive.",
            )

        existing_res = await db.execute(
            select(BookingAvailability).where(
                BookingAvailability.venue_id == payload.venue_id,
                BookingAvailability.booked_date == payload.booked_date,
                BookingAvailability.is_locked == True,
            )
        )
        existing_locks = list(existing_res.scalars().all())

        for lock in existing_locks:
            if (
                lock.slot == "full_day"
                or payload.slot == "full_day"
                or lock.slot == payload.slot
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Venue is already reserved for '{lock.slot}' on {payload.booked_date}.",
                )

        booking = BookingAvailability(
            venue_id=payload.venue_id,
            booked_date=payload.booked_date,
            slot=payload.slot,
            celebration_type=payload.celebration_type,
            is_locked=True,
        )
        db.add(booking)
        await db.commit()
        await db.refresh(booking)
        return booking

    @staticmethod
    async def release_booking_slot(
        db: AsyncSession,
        booking_id: int,
    ) -> Optional[BookingAvailability]:
        """Unlocks an existing booking slot by ID."""
        res = await db.execute(
            select(BookingAvailability).where(BookingAvailability.id == booking_id)
        )
        booking = res.scalars().first()
        if not booking:
            return None

        booking.is_locked = False
        await db.commit()
        await db.refresh(booking)
        return booking
