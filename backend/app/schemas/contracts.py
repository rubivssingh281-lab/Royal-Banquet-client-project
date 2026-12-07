from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u200b-\u200d\ufeff\u202a-\u202e\u2066-\u2069]")
_UNSAFE_HTML_RE = re.compile(r"<\s*/?\s*[a-zA-Z][^>]*>|[<>]|(?:javascript|vbscript|data):", re.IGNORECASE)
_FORMULA_LEAD_RE = re.compile(r"^[=@\t\r]")
_NAME_RE = re.compile(r"^[A-Za-z\u0900-\u097F\s.'-]{2,120}$")
_REPEATED_DIGITS_RE = re.compile(r"^(\d)\1{6,}$")

ALLOWED_CELEBRATION_TYPES = {
    "Grand Wedding & Reception",
    "Pre-Wedding Function (Sangeet / Haldi / Mehndi)",
    "Milestone Anniversary (Silver / Golden Jubilee)",
    "Roka / Engagement Ceremony",
    "Other Family Milestone",
}

ALLOWED_GUEST_TIERS = {
    "Intimate (100 – 300 Guests)",
    "Intimate (100 - 300 Guests)",
    "Medium (300 – 600 Guests)",
    "Medium (300 - 600 Guests)",
    "Grand Gala (600 – 1,200+ Guests)",
    "Grand Gala (600 - 1,200+ Guests)",
}


def sanitize_plain_text(value: str, *, allow_newlines: bool = False, forbid_formula: bool = True) -> str:
    """Strips invisible/control chars and rejects HTML/script or CSV formula injection payloads."""
    cleaned = _CONTROL_CHAR_RE.sub("", value)
    if not allow_newlines:
        cleaned = re.sub(r"[\r\n]+", " ", cleaned)
    cleaned = cleaned.strip()
    if _UNSAFE_HTML_RE.search(cleaned):
        raise ValueError("Input contains disallowed HTML or script characters.")
    if forbid_formula and _FORMULA_LEAD_RE.search(cleaned):
        raise ValueError("Input cannot begin with formula or control characters.")
    return cleaned


# ─── COMMON & RFC 9457 SCHEMAS ──────────────────────────────────────────────

class ProblemDetail(BaseModel):
    """RFC 9457 standardized problem response."""
    model_config = ConfigDict(extra="forbid")

    type: str = Field(default="about:blank", description="URI reference identifying problem type")
    title: str = Field(..., description="Short human-readable summary of problem")
    status: int = Field(..., description="HTTP status code")
    detail: str = Field(..., description="Human-readable explanation specific to this occurrence")
    instance: Optional[str] = Field(default=None, description="URI reference identifying specific occurrence")


# ─── INQUIRY CONTRACTS ──────────────────────────────────────────────────────

class InquiryCreateDTO(BaseModel):
    """Payload received from the frontend reservation & consultation form."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    full_name: str = Field(..., min_length=2, max_length=120, description="Full name of contact person")
    phone: str = Field(..., min_length=7, max_length=20, description="Mobile / WhatsApp number")
    email: EmailStr = Field(..., max_length=254, description="Valid contact email address")
    celebration_type: str = Field(..., min_length=2, max_length=100, description="Type of event/celebration")
    estimated_guests: str = Field(..., min_length=2, max_length=60, description="Guest tier (e.g. 100-300, 300-600, 600-1200+)")
    preferred_date: str = Field(..., min_length=10, max_length=10, description="Preferred event date (YYYY-MM-DD)")
    venue_id: Optional[int] = Field(default=None, ge=1, description="Preferred venue ID if pre-selected")
    message: Optional[str] = Field(default=None, max_length=2000, description="Special vision, traditions, or dietary requests")

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        cleaned = sanitize_plain_text(v)
        if not _NAME_RE.match(cleaned):
            raise ValueError("Full name must contain 2 to 120 valid alphabetic characters.")
        return cleaned

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        cleaned_text = sanitize_plain_text(v)
        cleaned = re.sub(r"[\s\-\(\)\.]", "", cleaned_text)
        digits_only = cleaned.lstrip("+")
        if not re.match(r"^\+?[0-9]{7,15}$", cleaned) or _REPEATED_DIGITS_RE.match(digits_only):
            raise ValueError("Phone number must contain 7 to 15 valid digits, optionally prefixed with '+'")
        return cleaned_text

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return str(v).strip().lower()

    @field_validator("celebration_type")
    @classmethod
    def validate_celebration_type(cls, v: str) -> str:
        cleaned = sanitize_plain_text(v)
        if cleaned not in ALLOWED_CELEBRATION_TYPES:
            raise ValueError("Unsupported celebration type selected.")
        return cleaned

    @field_validator("estimated_guests")
    @classmethod
    def validate_estimated_guests(cls, v: str) -> str:
        cleaned = sanitize_plain_text(v)
        if cleaned not in ALLOWED_GUEST_TIERS:
            raise ValueError("Unsupported estimated guest tier selected.")
        return cleaned

    @field_validator("preferred_date")
    @classmethod
    def validate_preferred_date(cls, v: str) -> str:
        cleaned = sanitize_plain_text(v)
        try:
            parsed = date.fromisoformat(cleaned)
        except ValueError as exc:
            raise ValueError("Preferred date must be a valid YYYY-MM-DD date.") from exc
        today = date.today()
        if parsed < today:
            raise ValueError("Preferred date cannot be in the past.")
        if parsed.year > today.year + 5:
            raise ValueError("Preferred date cannot be more than 5 years in the future.")
        return parsed.isoformat()

    @field_validator("message")
    @classmethod
    def validate_message(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = sanitize_plain_text(v, allow_newlines=True)
        return cleaned or None


class InquiryUpdateStatusDTO(BaseModel):
    """Concierge update payload for managing inquiry status."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    status: str = Field(..., pattern="^(pending|contacted|confirmed|cancelled)$")
    admin_notes: Optional[str] = Field(default=None, max_length=2000)

    @field_validator("admin_notes")
    @classmethod
    def validate_admin_notes(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = sanitize_plain_text(v, allow_newlines=True)
        return cleaned or None


class InquiryResponseDTO(BaseModel):
    """Output DTO for family inquiry."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    phone: str
    email: str
    celebration_type: str
    estimated_guests: str
    preferred_date: str
    venue_id: Optional[int] = None
    message: Optional[str] = None
    status: str
    admin_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# ─── VENUE CONTRACTS ────────────────────────────────────────────────────────

class VenueResponseDTO(BaseModel):
    """Output DTO for banquet venue."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    tagline: str
    address: str
    locality: str
    min_capacity: int
    max_capacity: int
    description: str
    features: List[str]
    image_url: str
    is_active: bool


# ─── AVAILABILITY CONTRACTS ─────────────────────────────────────────────────

class AvailabilityCheckResponseDTO(BaseModel):
    """Result of calendar and date capacity inquiry."""
    date: str
    is_available: bool
    recommended_venue: str
    recommended_venue_id: Optional[int] = None
    guest_tier: str
    recommendation_notes: str
    conflicting_bookings_count: int


class QuoteEstimateResponseDTO(BaseModel):
    """Authoritative server-side celebration package estimate."""
    celebration_type: str
    guest_tier: str
    season: str
    recommended_venue: str
    estimated_min_inr: int
    estimated_max_inr: int
    formatted_range: str
    included_highlights: List[str]


class BookingSlotCreateDTO(BaseModel):
    """Admin payload to lock a venue date and slot."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    venue_id: int = Field(..., ge=1)
    booked_date: str = Field(..., min_length=10, max_length=10)
    slot: str = Field(default="evening", pattern="^(morning|evening|full_day)$")
    celebration_type: str = Field(default="Grand Wedding & Reception", min_length=2, max_length=100)

    @field_validator("booked_date")
    @classmethod
    def validate_booked_date(cls, v: str) -> str:
        cleaned = sanitize_plain_text(v)
        try:
            parsed = date.fromisoformat(cleaned)
        except ValueError as exc:
            raise ValueError("Booked date must be a valid YYYY-MM-DD date.") from exc
        if parsed < date.today():
            raise ValueError("Booked date cannot be in the past.")
        return parsed.isoformat()

    @field_validator("celebration_type")
    @classmethod
    def validate_booking_celebration(cls, v: str) -> str:
        return sanitize_plain_text(v)


class BookingSlotResponseDTO(BaseModel):
    """Output DTO for a venue booking slot."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    venue_id: int
    booked_date: str
    slot: str
    celebration_type: str
    is_locked: bool
    created_at: datetime


# ─── TESTIMONIAL CONTRACTS ──────────────────────────────────────────────────

class TestimonialCreateDTO(BaseModel):
    """Public customer review submission."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    author_names: str = Field(..., min_length=2, max_length=120)
    event_type: str = Field(default="Family Celebration", min_length=2, max_length=100)
    rating: int = Field(default=5, ge=1, le=5)
    review_text: str = Field(..., min_length=10, max_length=2000)

    @field_validator("author_names", "event_type")
    @classmethod
    def validate_meta(cls, v: str) -> str:
        return sanitize_plain_text(v)

    @field_validator("review_text")
    @classmethod
    def validate_review_text(cls, v: str) -> str:
        return sanitize_plain_text(v, allow_newlines=True)


class TestimonialResponseDTO(BaseModel):
    """Output DTO for approved testimonials."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    author_names: str
    event_type: str
    rating: int
    review_text: str
    created_at: datetime


# ─── BLOG CONTRACTS ─────────────────────────────────────────────────────────

class BlogPostResponseDTO(BaseModel):
    """Output DTO for wedding insights & blog articles."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    category: str
    published_date: str
    excerpt: str
    content: str
    cover_image: str
    read_time: str


# ─── AUTH CONTRACTS ─────────────────────────────────────────────────────────

class LoginRequestDTO(BaseModel):
    """Admin login credentials."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    username: EmailStr = Field(..., max_length=254, description="Admin email address")
    password: str = Field(..., min_length=6, max_length=128, description="Admin password")


class TokenResponseDTO(BaseModel):
    """JWT bearer token response."""
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user_email: str
    full_name: str
    role: str
