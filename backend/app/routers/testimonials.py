from __future__ import annotations

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database import get_db
from backend.app.models.entities import AdminUser, Testimonial
from backend.app.schemas.contracts import (
    TestimonialCreateDTO,
    TestimonialResponseDTO,
)
from backend.app.services.auth_service import get_current_admin
from backend.app.services.cache_service import public_read_cache
from backend.app.services.rate_limiter import testimonial_rate_limiter
from backend.app.services.security_audit import log_security_event

router = APIRouter(prefix="/testimonials", tags=["Family Love Letters & Testimonials"])


@router.get("", response_model=List[TestimonialResponseDTO], summary="List Approved Love Letters")
async def get_testimonials(db: AsyncSession = Depends(get_db)):
    """Returns curated 5-star testimonials from celebrating families."""
    cached = public_read_cache.get("testimonials:approved")
    if cached is not None:
        return cached
    res = await db.execute(
        select(Testimonial).where(Testimonial.is_approved == True).order_by(desc(Testimonial.created_at))
    )
    items = [TestimonialResponseDTO.model_validate(t) for t in res.scalars().all()]
    public_read_cache.set("testimonials:approved", items)
    return items


@router.post(
    "",
    response_model=TestimonialResponseDTO,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(testimonial_rate_limiter)],
    summary="Submit Family Review",
)
async def submit_testimonial(payload: TestimonialCreateDTO, db: AsyncSession = Depends(get_db)):
    """Allows celebration guests to submit feedback and love letters."""
    testimonial = Testimonial(
        author_names=payload.author_names.strip(),
        event_type=payload.event_type.strip(),
        rating=payload.rating,
        review_text=payload.review_text.strip(),
        is_approved=False  # Requires admin moderation to prevent stored XSS and content defacement
    )
    db.add(testimonial)
    await db.commit()
    await db.refresh(testimonial)
    return testimonial


@router.patch(
    "/{testimonial_id}/approve",
    response_model=TestimonialResponseDTO,
    summary="Approve or Hide a Family Testimonial (Admin Concierge Only)",
)
async def moderate_testimonial(
    request: Request,
    testimonial_id: int = Path(..., ge=1),
    approved: bool = Query(True, description="Set true to publish or false to hide"),
    current_admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Moderates a submitted testimonial before public display."""
    res = await db.execute(select(Testimonial).where(Testimonial.id == testimonial_id))
    testimonial = res.scalars().first()
    if not testimonial:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Testimonial not found.",
        )
    testimonial.is_approved = approved
    await db.commit()
    await db.refresh(testimonial)
    public_read_cache.invalidate("testimonials:approved")
    log_security_event(
        "TESTIMONIAL_MODERATED",
        actor=current_admin.email,
        client_ip=request.client.host if request.client else "unknown",
        resource=f"/api/v1/testimonials/{testimonial_id}/approve",
        details={"approved": approved},
    )
    return testimonial
