# The Royal Banquet Palace

A luxury editorial web application and high-performance backend for **The Royal Banquet Palace & Grand Ballrooms** in Dwarka, Delhi. This project combines a stunning **Wedding Dress White** aesthetic with multi-generational family hospitality features and a robust asynchronous REST API backed by SQLAlchemy and SQLite/PostgreSQL.

## 🎯 Project Overview

The Royal Banquet Palace platform serves as a comprehensive digital solution for luxury wedding and event venues. It bridges the gap between elegant visual presentation and powerful backend functionality, enabling seamless booking management, inquiry tracking, and venue discovery for families planning their most important celebrations.

### Key Value Propositions
- **Visual Excellence**: Editorial-grade design that reflects the prestige and sophistication of luxury banqueting
- **Operational Efficiency**: Automated booking management and inquiry workflows that reduce administrative overhead
- **Family-Centric Design**: Features specifically tailored for multi-generational family celebrations and traditional Indian wedding customs
- **Scalable Architecture**: Built to handle growing traffic and expanding venue portfolios

---

## 🕊️ Design Philosophy & Features

### 1. Wedding Dress White & Editorial Palette

The visual identity is meticulously crafted to evoke the purity, elegance, and timelessness associated with luxury weddings.

**Color System Breakdown:**
- **Primary Neutrals**:
  - Pure Silk White (`#ffffff`) - Main background surfaces
  - Lustrous Pearl White (`#fcfbf9`) - Secondary backgrounds and cards
  - Alabaster Cream (`#f8f6f0`) - Subtle depth and layering
  - Chantilly Lace borders - Delicate accent elements

- **Accent Colors**:
  - Muted Royal Champagne Gold (`#c5a059`) - Primary CTAs and highlights
  - Soft Golden Shimmer (`#e5d2ac`) - Subtle gradients and hover states
  - Antique Brass (`#997836`) - Textured borders and decorative elements

- **Typography Hierarchy**:
  - Headings: *Cormorant Garamond* (serif) & *Cinzel* (display) in Obsidian/Calligraphy Charcoal (`#1a1816`)
  - Body Text: *Montserrat* & *Raleway* (sans-serif) for optimal readability
  - Line heights and letter spacing optimized for editorial reading experience

**Design Implementation:**
- CSS variables for consistent theming across all components
- Responsive breakpoints ensuring visual integrity on all devices
- Accessibility-first approach with WCAG 2.1 AA compliance
- Micro-interactions that enhance user engagement without overwhelming

### 2. Multi-Generational Family Hospitality

The platform is designed with the unique needs of Indian multi-generational families in mind, ensuring comfort and cultural appropriateness for all age groups.

**Elder-Friendly Features:**
- **Physical Accessibility**: 100% step-free venue transitions, elevator access integration, and cushioned seating options
- **Comfort Zones**: Calm conversation lounges designed for grandparents and elderly family members
- **Cultural Integration**: Dedicated spaces and logistics for:
  - Baraat processions with proper crowd management
  - Ceremonial Mandaps with traditional positioning
  - Sangeet performances with appropriate acoustics
  - Haldi rituals with water management considerations

**Culinary Excellence:**
- **Heirloom Banqueting**: Menu planning supporting:
  - Pure vegetarian options for Jain families
  - Authentic Awadhi cuisine for traditional celebrations
  - Regional multi-cuisine spreads honoring family recipes
  - Dietary restriction accommodations

**Private Family & Bridal Suites:**
- Opulent, climate-controlled sanctuaries for:
  - Pre-wedding prayers and blessings
  - Bridal preparation and dressing
  - Family consultations and planning sessions
  - Post-ceremony rest periods

### 3. Backend & Database Capabilities

The backend infrastructure provides enterprise-grade functionality while maintaining simplicity and ease of deployment.

**FastAPI Core & Clean Architecture:**
- **Asynchronous Design**: All endpoints leverage async/await for maximum throughput
- **Pydantic v2 Schemas**: Type-safe data validation and serialization
- **RFC 9457 Problem Details**: Standardized error responses for API clients
- **Dependency Injection**: Clean separation of concerns through FastAPI's DI system
- **Automatic Documentation**: Interactive API docs at `/docs` and `/redoc`

**Dual Database Compatibility:**
- **SQLite (Default)**: Zero-configuration development with `royal_banquet.db`
- **PostgreSQL (Production)**: Easy migration via `DATABASE_URL` environment variable
- **Async SQLAlchemy**: Full async support for non-blocking database operations
- **Connection Pooling**: Optimized for high-concurrency scenarios

**Authentic Scraped WordPress Seeding:**
- **Data Migration**: Automatic population from `scraped_redesign_copy` directory
- **Content Types**:
  - Venue information with detailed specifications
  - WordPress blog articles for SEO and content marketing
  - Customer testimonials with authenticity verification
  - Booking slot availability data
- **Seed Script**: `backend/app/seed.py` handles database initialization

**CRM Consultation Pipeline:**
- **Inquiry Management**: Complete lifecycle tracking from initial contact to resolution
- **Status Workflow**: `pending` → `contacted` → `confirmed` → `cancelled`
- **Admin Analytics**: Dashboard for monitoring inquiry trends and conversion rates
- **Automated Notifications**: Email alerts for new inquiries and status changes

**Calendar & Capacity Engine:**
- **Dynamic Capacity Matching**: Real-time availability checking based on:
  - Venue size and configuration
  - Expected guest count
  - Service requirements (catering, entertainment, etc.)
- **Conflict Detection**: Prevents double-booking across multiple venues
- **Tiered Pricing**: Different capacity tiers with corresponding pricing structures
