from __future__ import annotations

from typing import Any, Dict, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database import get_db
from backend.app.schemas.contracts import (
    AvailabilityCheckResponseDTO,
    QuoteEstimateResponseDTO,
)
from backend.app.services.availability_service import AvailabilityService

router = APIRouter(prefix="/availability", tags=["Date & Capacity Availability"])


@router.get(
    "/check",
    response_model=AvailabilityCheckResponseDTO,
    summary="Check Date Availability & Ballroom Recommendation"
)
async def check_availability(
    date: str = Query(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="Target celebration date in YYYY-MM-DD format"),
    guests: str = Query("medium", max_length=40, pattern=r"^[a-zA-Z0-9\s\-–+,]+$", description="Guest count tier (e.g. intimate, medium, grand)"),
    db: AsyncSession = Depends(get_db)
):
    """
    Evaluates date availability against existing reservations and recommends
    the optimal ballroom layout for the specified guest count.
    """
    return await AvailabilityService.check_availability(db, date=date, guest_count=guests)


@router.get(
    "/calendar",
    response_model=List[Dict[str, Any]],
    summary="Get Monthly Reservation Availability Calendar"
)
async def get_monthly_calendar(
    month: str = Query(..., pattern=r"^\d{4}-(0[1-9]|1[0-2])$", description="Target month in YYYY-MM format (e.g. 2026-12)"),
    db: AsyncSession = Depends(get_db)
):
    """Returns booked dates and slots across all ballrooms for a given calendar month."""
    return await AvailabilityService.get_month_calendar(db, year_month=month)


@router.get(
    "/quote",
    response_model=QuoteEstimateResponseDTO,
    summary="Estimate Celebration Package Range (INR)",
)
async def estimate_package_quote(
    celebration_type: str = Query("Grand Wedding & Reception", min_length=2, max_length=100),
    guest_tier: str = Query("medium", min_length=2, max_length=60),
    season: str = Query("standard", pattern="^(standard|peak)$"),
):
    """Returns a server-computed INR package estimate and recommended ballroom."""
    return AvailabilityService.estimate_quote(
        celebration_type=celebration_type,
        guest_tier=guest_tier,
        season=season,
    )
