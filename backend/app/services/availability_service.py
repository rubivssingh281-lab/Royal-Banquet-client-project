from __future__ import annotations

from typing import Any, Dict, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.entities import BookingAvailability, Venue
from backend.app.schemas.contracts import AvailabilityCheckResponseDTO


class AvailabilityService:
    """Service evaluating event dates and palatial venue capacities."""

    @staticmethod
    async def check_availability(
        db: AsyncSession,
        date: str,
        guest_count: str
    ) -> AvailabilityCheckResponseDTO:
        """
        Evaluates venue capacity and availability for a requested date and guest tier.
        """
        # Fetch venues
        res_venues = await db.execute(select(Venue).where(Venue.is_active == True))
        venues = list(res_venues.scalars().all())

        # Check existing bookings for the specified date
        res_bookings = await db.execute(
            select(BookingAvailability).where(BookingAvailability.booked_date == date)
        )
        bookings = list(res_bookings.scalars().all())
        conflicting_count = len(bookings)

        lower_tier = guest_count.lower()
        if "grand" in lower_tier or "1200" in lower_tier or "600" in lower_tier:
            target_slug = "the-royal-palace"
            tier_label = "Grand Gala (600 – 1,200+ Guests)"
            rec_notes = (
                "The Royal Palace Grand Ballroom is recommended for 600 to 1,200+ guests. "
                "Features soaring ceilings, crystal chandeliers, expansive dining halls, and full valet parking."
            )
        elif "intimate" in lower_tier or "300" in lower_tier:
            target_slug = "the-royal-banquet"
            tier_label = "Intimate Gathering (100 – 300 Guests)"
            rec_notes = (
                "The Royal Banquet Ballroom is tailor-made for intimate gatherings (100–300 guests). "
                "Provides acoustic staging, private family lounges, and an intimate royal ambiance."
            )
        else:
            target_slug = "the-royal-banquet"
            tier_label = "Medium Celebration (300 – 600 Guests)"
            rec_notes = (
                "The Royal Banquet (Main Ballroom) accommodates 300 to 600 guests comfortably, "
                "with step-free transitions and seamless mandap-to-dining flow."
            )

        rec_venue = next((v for v in venues if v.slug == target_slug), None)
        rec_venue_name = rec_venue.name if rec_venue else "The Royal Banquet Palace"
        rec_venue_id = rec_venue.id if rec_venue else None

        # Check if the specific recommended venue is locked on this date
        venue_booked = any(b.venue_id == rec_venue_id and b.is_locked for b in bookings) if rec_venue_id else False

        is_available = not venue_booked

        if venue_booked:
            rec_notes += " Note: The preferred evening slot has a pending reservation; our concierge can offer the morning/afternoon slot or an adjacent weekend date."

        return AvailabilityCheckResponseDTO(
            date=date,
            is_available=is_available,
            recommended_venue=rec_venue_name,
            recommended_venue_id=rec_venue_id,
            guest_tier=tier_label,
            recommendation_notes=rec_notes,
            conflicting_bookings_count=conflicting_count
        )

    @staticmethod
    async def get_month_calendar(
        db: AsyncSession,
        year_month: str
    ) -> List[Dict[str, Any]]:
        """
        Returns list of reserved dates within a YYYY-MM prefix.
        """
        query = select(BookingAvailability).where(
            BookingAvailability.booked_date.like(f"{year_month}%")
        )
        res = await db.execute(query)
        bookings = res.scalars().all()

        return [
            {
                "date": b.booked_date,
                "venue_id": b.venue_id,
                "slot": b.slot,
                "celebration_type": b.celebration_type,
                "is_locked": b.is_locked
            }
            for b in bookings
        ]

    @staticmethod
    def estimate_quote(
        celebration_type: str,
        guest_tier: str,
        season: str = "standard",
    ) -> Dict[str, Any]:
        """Computes an authoritative server-side package range in INR."""
        base_per_guest = 2200
        lower_type = celebration_type.lower()
        if "wedding" in lower_type:
            base_per_guest = 2600
        elif "roka" in lower_type or "engagement" in lower_type:
            base_per_guest = 2400
        elif "anniversary" in lower_type:
            base_per_guest = 2000

        lower_tier = guest_tier.lower()
        if "grand" in lower_tier or "600" in lower_tier or "1,200" in lower_tier:
            guests_mid = 850
            venue_name = "The Royal Palace (Grand Ballroom)"
            tier_label = "Grand Gala (600 – 1,200+ Guests)"
        elif "intimate" in lower_tier or "100" in lower_tier:
            guests_mid = 200
            venue_name = "The Royal Banquet (Intimate Ballroom)"
            tier_label = "Intimate (100 – 300 Guests)"
        else:
            guests_mid = 450
            venue_name = "The Royal Banquet (Main Ballroom)"
            tier_label = "Medium (300 – 600 Guests)"

        season_factor = 1.15 if season == "peak" else 1.0
        raw_min = int((base_per_guest * guests_mid + 65000) * season_factor)
        est_min = round(raw_min / 5000) * 5000
        est_max = round((est_min * 1.25) / 5000) * 5000

        return {
            "celebration_type": celebration_type,
            "guest_tier": tier_label,
            "season": season,
            "recommended_venue": venue_name,
            "estimated_min_inr": est_min,
            "estimated_max_inr": est_max,
            "formatted_range": f"₹{est_min:,} – ₹{est_max:,}",
            "included_highlights": [
                "100% step-free elder access & elevator transitions",
                "Private climate-controlled bridal & family suite",
                "Dedicated family concierge & valet parking",
                "Pure vegetarian, Jain & multi-cuisine kitchen options",
            ],
        }
