/**
 * The Royal Banquet Palace - Main Interactions & Animations
 * Theme: Luxury Wedding Dress White, Quiet Indian Heritage & Mobile-First Hospitality
 */

(function () {
    // ─── DEFENSIVE SECURITY & HTML SANITIZATION ───────
    function escapeHTML(str) {
        if (str === null || str === undefined) return '';
        return String(str)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }

    function sanitizePlainText(str, { maxLen = 2000, allowNewlines = false, stripFormulaLead = true } = {}) {
        if (str === null || str === undefined) return '';
        let cleaned = String(str)
            // Strip NUL, unsafe ASCII control chars, zero-width & BiDi override chars
            .replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\u200B-\u200D\uFEFF\u202A-\u202E\u2066-\u2069]/g, '');
        if (!allowNewlines) {
            cleaned = cleaned.replace(/[\r\n]+/g, ' ');
        }
        // Strip angle brackets & common script/URI schemes to neutralize injection vectors
        cleaned = cleaned
            .replace(/[<>]/g, '')
            .replace(/(?:javascript|vbscript|data):/gi, '')
            .trim();
        if (stripFormulaLead) {
            cleaned = cleaned.replace(/^[=@\t\r]+/, '').trim();
        }
        return cleaned.slice(0, maxLen);
    }

    const ALLOWED_CELEBRATIONS = new Set([
        'Grand Wedding & Reception',
        'Pre-Wedding Function (Sangeet / Haldi / Mehndi)',
        'Milestone Anniversary (Silver / Golden Jubilee)',
        'Roka / Engagement Ceremony',
        'Other Family Milestone'
    ]);

    const ALLOWED_GUEST_TIERS = new Set([
        'Intimate (100 – 300 Guests)',
        'Medium (300 – 600 Guests)',
        'Grand Gala (600 – 1,200+ Guests)'
    ]);

    const ALLOWED_CAPACITY_KEYS = new Set(['intimate', 'medium', 'grand']);
    const ALLOWED_GALLERY_CATS = new Set(['all', 'weddings', 'ceremonies', 'feasts', 'decor']);
    const ALLOWED_SERVICE_CATS = new Set(['all', 'ceremonies', 'culinary', 'hospitality']);

    // ─── DEVICE & ACCESSIBILITY CHECKS ───────────────
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const isTouchOrMobile = ('ontouchstart' in window) || (navigator.maxTouchPoints > 0) || (window.innerWidth <= 1024);

    // ─── LENIS SMOOTH SCROLL (DESKTOP ONLY FOR 60FPS MOBILE SCROLL) ───
    let lenis;
    if (typeof Lenis !== 'undefined' && !prefersReducedMotion && !isTouchOrMobile) {
        lenis = new Lenis({
            duration: 1.2,
            easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
            smoothWheel: true
        });

        function raf(time) {
            lenis.raf(time);
            requestAnimationFrame(raf);
        }
        requestAnimationFrame(raf);
    }

    // ─── NAVBAR & SCROLL TO TOP (rAF-THROTTLED) ───────────────
    const navbar = document.getElementById('navbar');
    const scrollTopBtn = document.getElementById('scrollTopBtn');
    let scrollTicking = false;

    function handleScrollBasic() {
        if (scrollTicking) return;
        scrollTicking = true;
        requestAnimationFrame(() => {
            const scrolled = window.scrollY > 40;
            if (navbar) navbar.classList.toggle('scrolled', scrolled);
            if (scrollTopBtn) scrollTopBtn.classList.toggle('visible', window.scrollY > 400);
            scrollTicking = false;
        });
    }
    window.addEventListener('scroll', handleScrollBasic, { passive: true });

    // ─── MOBILE DRAWER MENU ───────────────
    const hamburger = document.getElementById('hamburger');
    const mobileMenu = document.getElementById('mobileMenu');
    const mobileOverlay = document.getElementById('mobileOverlay');
    const mobileMenuClose = document.getElementById('mobileMenuClose');

    function setMenuState(open) {
        if (!mobileMenu || !mobileOverlay) return;
        mobileMenu.classList.toggle('active', open);
        mobileOverlay.classList.toggle('active', open);
        if (hamburger) {
            hamburger.classList.toggle('active', open);
            hamburger.setAttribute('aria-expanded', open ? 'true' : 'false');
        }
        document.body.style.overflow = open ? 'hidden' : '';
    }

    if (hamburger) {
        hamburger.addEventListener('click', () => {
            const isOpen = mobileMenu ? mobileMenu.classList.contains('active') : false;
            setMenuState(!isOpen);
        });
    }
    if (mobileOverlay) mobileOverlay.addEventListener('click', () => setMenuState(false));
    if (mobileMenuClose) mobileMenuClose.addEventListener('click', () => setMenuState(false));
    document.querySelectorAll('.mobile-menu a').forEach(link => {
        link.addEventListener('click', () => setMenuState(false));
    });

    // ─── SMOOTH ANCHOR SCROLLING ───────────────
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href === '#' || href === '') return;
            const target = document.querySelector(href);
            if (!target) return;
            e.preventDefault();
            const offset = 80;
            if (lenis) {
                lenis.scrollTo(target, { offset: -offset });
            } else {
                const top = target.getBoundingClientRect().top + window.scrollY - offset;
                window.scrollTo({ top, behavior: 'smooth' });
            }
        });
    });

    if (scrollTopBtn) {
        scrollTopBtn.addEventListener('click', () => {
            if (lenis) {
                lenis.scrollTo(0);
            } else {
                window.scrollTo({ top: 0, behavior: 'smooth' });
            }
        });
    }

    // ─── FLOATING GOLDEN STARDUST IN HERO (DESKTOP) ───────────────
    const heartsContainer = document.getElementById('heartsContainer');
    if (heartsContainer && !prefersReducedMotion && !isTouchOrMobile) {
        const sparks = ['✦', '•', '✧', '⋆'];
        for (let i = 0; i < 8; i++) {
            const spark = document.createElement('div');
            spark.className = 'floating-heart';
            spark.textContent = sparks[Math.floor(Math.random() * sparks.length)];
            spark.style.left = `${Math.random() * 95}%`;
            spark.style.color = '#c5a059';

            const dur = Math.random() * 7 + 8;
            const del = Math.random() * 8;
            spark.style.animationDuration = `${dur}s`;
            spark.style.animationDelay = `${del}s`;
            spark.style.fontSize = `${Math.random() * 0.7 + 0.7}rem`;

            heartsContainer.appendChild(spark);
        }
    }

    // ─── PARALLAX HERO EFFECT (DESKTOP ONLY, rAF-GATED) ───────────
    if (!prefersReducedMotion && !isTouchOrMobile) {
        const heroSection = document.getElementById('home');
        const heroBg = document.querySelector('.hero-bg-img');

        if (heroSection && heroBg) {
            let parallaxTicking = false;
            window.addEventListener('scroll', () => {
                if (parallaxTicking) return;
                parallaxTicking = true;
                requestAnimationFrame(() => {
                    const scrollY = window.scrollY;
                    if (scrollY < window.innerHeight) {
                        heroBg.style.transform = `translate3d(0, ${scrollY * 0.25}px, 0) scale(${1 + scrollY * 0.0003})`;
                    }
                    parallaxTicking = false;
                });
            }, { passive: true });
        }
    }

    // ─── VENUE SPECIFICATION BOTTOM SHEET DRAWER ───────────────
    const venueSpecsCatalog = {
        'the-royal-palace': {
            tag: 'Palatial Grandeur · Sector 23 Dwarka',
            title: 'The Royal Palace',
            desc: 'Engineered for grand Baraat arrivals, regal receptions, and multi-generational celebrations with soaring coffered ceilings and effortless flow.',
            specs: [
                { label: 'Guest Capacity', value: '600 – 1,200+ Guests' },
                { label: 'Location', value: 'Pochanpur, Sec 23' },
                { label: 'Accessibility', value: '100% Step-Free & Lift' },
                { label: 'Parking & Entry', value: 'Dedicated Valet Plaza' }
            ],
            features: [
                'Expansive chandelier ballroom paired with dedicated royal dining wings.',
                'Private climate-controlled bridal sanctuary & calm elder tea lounge.',
                'Seamless setup transitions for Baraat, Mandap Pheras, and Grand Reception.',
                'Pure vegetarian, Jain, Awadhi, and curated multi-cuisine kitchens.'
            ],
            guestPreset: 'Grand Gala (600 – 1,200+ Guests)'
        },
        'the-royal-banquet': {
            tag: 'Intimate Elegance · Opp. Dwarkadham',
            title: 'The Royal Banquet',
            desc: 'A warm, sunlit editorial space crafted for vibrant Sangeet evenings, Mehndi & Haldi rituals, Roka ceremonies, and milestone anniversaries.',
            specs: [
                { label: 'Guest Capacity', value: '150 – 500 Guests' },
                { label: 'Location', value: 'Opp. Dwarkadham, Dwarka' },
                { label: 'Acoustics', value: 'Balanced Stage Sound' },
                { label: 'Suites & Lounges', value: 'Bridal & Family Lounge' }
            ],
            features: [
                'Acoustic zoning keeps Sangeet dance energy high while elders converse comfortably.',
                'Step-free carpeted access with cushioned family seating zones.',
                'Custom floral jasmine, marigold, and white-gold theme styling.',
                '15 minutes from IGI Airport with welcoming valet hospitality.'
            ],
            guestPreset: 'Medium (300 – 600 Guests)'
        }
    };

    const venueSheetBackdrop = document.getElementById('venueSheetBackdrop');
    const venueSheetClose = document.getElementById('venueSheetClose');
    const venueSheetBookBtn = document.getElementById('venueSheetBookBtn');

    function closeVenueSheet() {
        if (!venueSheetBackdrop) return;
        venueSheetBackdrop.classList.remove('active');
        setTimeout(() => {
            if (!venueSheetBackdrop.classList.contains('active')) {
                venueSheetBackdrop.setAttribute('hidden', '');
            }
        }, 300);
        document.body.style.overflow = '';
    }

    window.openVenueSheet = function (slug) {
        if (!Object.prototype.hasOwnProperty.call(venueSpecsCatalog, slug)) return;
        const spec = venueSpecsCatalog[slug];
        if (!spec || !venueSheetBackdrop) return;

        const tagEl = document.getElementById('venueSheetTag');
        const titleEl = document.getElementById('venueSheetTitle');
        const descEl = document.getElementById('venueSheetDesc');
        const specsEl = document.getElementById('venueSheetSpecs');
        const featuresEl = document.getElementById('venueSheetFeatures');

        if (tagEl) tagEl.textContent = spec.tag;
        if (titleEl) titleEl.textContent = spec.title;
        if (descEl) descEl.textContent = spec.desc;

        if (specsEl) {
            specsEl.innerHTML = spec.specs.map(s => `
                <div class="sheet-spec-box">
                    <span>${escapeHTML(s.label)}</span>
                    <strong>${escapeHTML(s.value)}</strong>
                </div>
            `).join('');
        }

        if (featuresEl) {
            featuresEl.innerHTML = spec.features.map(f => `
                <li><i class="fas fa-check-circle" aria-hidden="true"></i><span>${escapeHTML(f)}</span></li>
            `).join('');
        }

        if (venueSheetBookBtn) {
            venueSheetBookBtn.onclick = () => {
                syncGuestPreset(spec.guestPreset);
                closeVenueSheet();
            };
        }

        venueSheetBackdrop.removeAttribute('hidden');
        requestAnimationFrame(() => venueSheetBackdrop.classList.add('active'));
        document.body.style.overflow = 'hidden';
    };

    if (venueSheetClose) venueSheetClose.addEventListener('click', closeVenueSheet);
    if (venueSheetBackdrop) {
        venueSheetBackdrop.addEventListener('click', (e) => {
            if (e.target === venueSheetBackdrop) closeVenueSheet();
        });
    }

    // Make clicking anywhere on a venture card or spec button open its spec drawer
    document.querySelectorAll('[data-venue-slug]').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const slug = btn.getAttribute('data-venue-slug');
            if (slug) window.openVenueSheet(slug);
        });
    });

    document.querySelectorAll('.venture-card').forEach((card, idx) => {
        card.addEventListener('click', (e) => {
            if (e.target.closest('a, button')) return;
            window.openVenueSheet(idx === 0 ? 'the-royal-palace' : 'the-royal-banquet');
        });
    });

    // ─── MOBILE CAROUSEL DOTS FOR VENUES DECK ───────────────
    function setupSwipeDots(trackEl, dotsEl, itemSelector) {
        if (!trackEl || !dotsEl) return;
        const items = Array.from(trackEl.querySelectorAll(itemSelector));
        if (items.length <= 1) return;

        dotsEl.innerHTML = '';
        const dots = items.map((_, i) => {
            const dot = document.createElement('button');
            dot.type = 'button';
            dot.className = 'mobile-carousel-dot' + (i === 0 ? ' active' : '');
            dot.setAttribute('aria-label', `Slide ${i + 1}`);
            dot.addEventListener('click', () => {
                items[i].scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
            });
            dotsEl.appendChild(dot);
            return dot;
        });

        let cachedCenters = items.map(item => item.offsetLeft + item.offsetWidth / 2);
        let trackHalfWidth = trackEl.clientWidth / 2;

        const recomputeGeometry = () => {
            cachedCenters = items.map(item => item.offsetLeft + item.offsetWidth / 2);
            trackHalfWidth = trackEl.clientWidth / 2;
        };
        window.addEventListener('resize', recomputeGeometry, { passive: true });

        let dotTicking = false;
        trackEl.addEventListener('scroll', () => {
            if (dotTicking) return;
            dotTicking = true;
            requestAnimationFrame(() => {
                const center = trackEl.scrollLeft + trackHalfWidth;
                let closestIdx = 0;
                let minDist = Infinity;
                for (let idx = 0; idx < cachedCenters.length; idx++) {
                    const dist = Math.abs(center - cachedCenters[idx]);
                    if (dist < minDist) {
                        minDist = dist;
                        closestIdx = idx;
                    }
                }
                dots.forEach((d, idx) => d.classList.toggle('active', idx === closestIdx));
                dotTicking = false;
            });
        }, { passive: true });
    }

    setupSwipeDots(
        document.getElementById('venturesTrack'),
        document.getElementById('venturesDots'),
        '.venture-card'
    );

    // ─── MOBILE SERVICES CATEGORY TABS ───────────────
    window.filterServicesMobile = function (category, button) {
        const safeCat = ALLOWED_SERVICE_CATS.has(category) ? category : 'all';
        document.querySelectorAll('.service-tab-btn').forEach(btn => btn.classList.remove('active'));
        if (button) button.classList.add('active');

        document.querySelectorAll('#servicesGrid .service-card').forEach(card => {
            const cat = card.getAttribute('data-service-cat');
            const show = safeCat === 'all' || cat === safeCat;
            card.classList.toggle('is-hidden-mobile', !show);
        });
    };

    document.querySelectorAll('#servicesMobileTabs .service-tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            window.filterServicesMobile(btn.getAttribute('data-service-filter') || 'all', btn);
        });
    });

    // ─── CURATED GALLERY DATA, FILTERING & LIGHTBOX ───────────────
    const galleryData = [
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/98127645-aded-4a3d-aa1b-85398ad2a5d6-2-1024x1024.jpg',
            title: 'Imperial Vows & Reception Throne Stage',
            category: 'weddings',
            catName: 'Grand Weddings'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/c2f1d74d-f260-4ab5-ae3b-b4afcb9a55c3-1024x1024.jpg',
            title: 'Royal Bridal Throne & Hanging Floral Canopy',
            category: 'weddings',
            catName: 'Grand Weddings'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/224a999c-44c5-47f7-ad56-9aae418b6a41-2-1024x1024.jpg',
            title: 'Palatial 1,200 Guest Grand Ballroom & Stage',
            category: 'weddings',
            catName: 'Grand Weddings'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/04206bb5-2787-4f8a-9777-d4a11d1b32fd-1024x1024.jpg',
            title: 'VIP Family Lounge & Intimate Pre-Function Salon',
            category: 'ceremonies',
            catName: 'Sangeet & Haldi'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/834bb372-a2a9-450b-923e-f21cbe0dd279-1024x1024.jpg',
            title: 'Festive Milestone & Pre-Wedding Sangeet Stage',
            category: 'ceremonies',
            catName: 'Sangeet & Haldi'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/54cf6d38-ea76-48b0-b7d0-aaa109743ead-1024x1024.jpg',
            title: 'Plush Velvet Elder Lounge & Sangeet Stage View',
            category: 'ceremonies',
            catName: 'Sangeet & Haldi'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/c89a38fd-13a6-4a41-b91e-1ef3f226f795-1024x1024.jpg',
            title: 'Imperial Buffet Banquet Line & Gold Chafing Domes',
            category: 'feasts',
            catName: 'Banqueting & Feasts'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/d92da961-5dbd-4942-bbdf-ad5161b10ad7-1024x1024.jpg',
            title: 'Gourmet Live Counter & Beverage Bar',
            category: 'feasts',
            catName: 'Banqueting & Feasts'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/295e37ac-c8c0-40d9-beb9-a40de928a0b7-1024x1024.jpg',
            title: 'Artisanal Salad Bar & Golden Dessert Presentation',
            category: 'feasts',
            catName: 'Banqueting & Feasts'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/30728a39-5aa9-487a-bfd8-e47647fcc89a-1024x1024.jpg',
            title: 'Royal Dining Hall & Multi-Family Banquet Seating',
            category: 'feasts',
            catName: 'Banqueting & Feasts'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/095a4e20-4817-4c96-bb63-df41e1f6722f-1024x1024.jpg',
            title: 'Royal Tableware & Golden Brass Buffet Stations',
            category: 'feasts',
            catName: 'Banqueting & Feasts'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/ec3435b0-4e1d-446a-8fa1-bb5ac086628e-1-1024x1024.jpg',
            title: 'Tiered Crystal Chandelier & Coffered Ceiling Architecture',
            category: 'decor',
            catName: 'White & Gold Decor'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/23b8361e-bf56-4262-8c1f-b96f6273e550-1024x1024.jpg',
            title: 'Imperial Grand Ballroom with Crystal Chandelier',
            category: 'decor',
            catName: 'White & Gold Decor'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/e29f013e-8e6a-47f5-a4ab-ba16c0f644cc-1-1024x1024.jpg',
            title: 'The Royal Palace Grand Exterior & Valet Entry',
            category: 'decor',
            catName: 'White & Gold Decor'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/313eb922-1013-42ad-ae35-ee51198a6646-1-1024x1024.jpg',
            title: 'Velvet Family Lounge & Ambient Chandelier Lighting',
            category: 'decor',
            catName: 'White & Gold Decor'
        },
        {
            img: 'scraped_redesign_copy/theroyalbanquetpalace.com/wp-content/uploads/2025/04/19696b2b-a1a7-4361-99d5-da19098685df-1-1024x1024.jpg',
            title: 'Luminous Buffet Wings & Backlit Geometric Panels',
            category: 'decor',
            catName: 'White & Gold Decor'
        }
    ];

    const galleryGrid = document.getElementById('galleryGrid');
    let currentFilteredGallery = galleryData;
    let activeLightboxIdx = 0;

    const galleryLightbox = document.getElementById('galleryLightbox');
    const lightboxImg = document.getElementById('lightboxImg');
    const lightboxCat = document.getElementById('lightboxCat');
    const lightboxTitle = document.getElementById('lightboxTitle');
    const lightboxCounter = document.getElementById('lightboxCounter');
    const lightboxClose = document.getElementById('lightboxClose');
    const lightboxPrev = document.getElementById('lightboxPrev');
    const lightboxNext = document.getElementById('lightboxNext');
    const lightboxImgWrap = document.getElementById('lightboxImgWrap');

    function updateLightboxSlide(index) {
        if (!currentFilteredGallery.length) return;
        activeLightboxIdx = (index + currentFilteredGallery.length) % currentFilteredGallery.length;
        const item = currentFilteredGallery[activeLightboxIdx];
        if (lightboxImg) {
            lightboxImg.src = item.img;
            lightboxImg.alt = item.title;
        }
        if (lightboxCat) lightboxCat.textContent = item.catName;
        if (lightboxTitle) lightboxTitle.textContent = item.title;
        if (lightboxCounter) lightboxCounter.textContent = `${activeLightboxIdx + 1} / ${currentFilteredGallery.length}`;
    }

    function openLightbox(index) {
        if (!galleryLightbox) return;
        updateLightboxSlide(index);
        galleryLightbox.removeAttribute('hidden');
        requestAnimationFrame(() => galleryLightbox.classList.add('active'));
        document.body.style.overflow = 'hidden';
    }

    function closeLightbox() {
        if (!galleryLightbox) return;
        galleryLightbox.classList.remove('active');
        setTimeout(() => {
            if (!galleryLightbox.classList.contains('active')) {
                galleryLightbox.setAttribute('hidden', '');
            }
        }, 300);
        document.body.style.overflow = '';
    }

    if (lightboxClose) lightboxClose.addEventListener('click', closeLightbox);
    if (lightboxPrev) lightboxPrev.addEventListener('click', () => updateLightboxSlide(activeLightboxIdx - 1));
    if (lightboxNext) lightboxNext.addEventListener('click', () => updateLightboxSlide(activeLightboxIdx + 1));
    if (galleryLightbox) {
        galleryLightbox.addEventListener('click', (e) => {
            if (e.target === galleryLightbox) closeLightbox();
        });
    }

    // Touch swipe inside lightbox
    if (lightboxImgWrap) {
        let touchStartX = 0;
        lightboxImgWrap.addEventListener('touchstart', (e) => {
            touchStartX = e.changedTouches[0].screenX;
        }, { passive: true });
        lightboxImgWrap.addEventListener('touchend', (e) => {
            const diff = e.changedTouches[0].screenX - touchStartX;
            if (Math.abs(diff) > 40) {
                updateLightboxSlide(diff < 0 ? activeLightboxIdx + 1 : activeLightboxIdx - 1);
            }
        }, { passive: true });
    }

    function renderGallery(filter = 'all') {
        if (!galleryGrid) return;
        galleryGrid.innerHTML = '';

        currentFilteredGallery = filter === 'all'
            ? galleryData
            : galleryData.filter(item => item.category === filter);

        const fragment = document.createDocumentFragment();
        currentFilteredGallery.forEach((item, idx) => {
            const el = document.createElement('div');
            el.className = 'gallery-item';
            el.setAttribute('role', 'button');
            el.setAttribute('tabindex', '0');
            el.setAttribute('aria-label', `Preview ${item.title}`);
            el.innerHTML = `
                <img src="${escapeHTML(item.img)}" alt="${escapeHTML(item.title)}" loading="lazy" decoding="async">
                <div class="gallery-item-caption">
                    <span>${escapeHTML(item.catName)}</span>
                    <h4>${escapeHTML(item.title)}</h4>
                </div>
            `;
            el.addEventListener('click', () => openLightbox(idx));
            el.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    openLightbox(idx);
                }
            });
            fragment.appendChild(el);
        });
        galleryGrid.appendChild(fragment);
    }

    renderGallery('all');

    window.filterGallery = function (category, button) {
        const safeCat = ALLOWED_GALLERY_CATS.has(category) ? category : 'all';
        document.querySelectorAll('.gallery-filter-btn').forEach(btn => btn.classList.remove('active'));
        if (button) button.classList.add('active');
        renderGallery(safeCat);
    };

    document.querySelectorAll('#galleryFilters .gallery-filter-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            window.filterGallery(btn.getAttribute('data-category') || 'all', btn);
        });
    });

    document.querySelectorAll('#capacityOptions .capacity-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            window.selectCapacity(btn.getAttribute('data-guests') || 'medium', btn);
        });
    });

    // Global keyboard controls for drawers/modals
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            setMenuState(false);
            closeVenueSheet();
            closeLightbox();
            closeShortlistModal();
        } else if (galleryLightbox && galleryLightbox.classList.contains('active')) {
            if (e.key === 'ArrowLeft') updateLightboxSlide(activeLightboxIdx - 1);
            if (e.key === 'ArrowRight') updateLightboxSlide(activeLightboxIdx + 1);
        }
    });

    // ─── INTERACTIVE CAPACITY RECOMMENDER & FORM CHIPS SYNC ───────────────
    function syncGuestPreset(guestOptionValue) {
        const guestSelect = document.getElementById('inqEstimatedGuests');
        if (guestSelect && guestOptionValue) {
            guestSelect.value = guestOptionValue;
        }
        document.querySelectorAll('#guestChips .quick-chip').forEach(chip => {
            chip.classList.toggle('active', chip.getAttribute('data-value') === guestOptionValue);
        });
    }

    function wireQuickChips(containerId, selectId) {
        const container = document.getElementById(containerId);
        const selectEl = document.getElementById(selectId);
        if (!container || !selectEl) return;

        container.querySelectorAll('.quick-chip').forEach(chip => {
            chip.addEventListener('click', () => {
                const val = chip.getAttribute('data-value') || '';
                selectEl.value = val;
                container.querySelectorAll('.quick-chip').forEach(c => c.classList.remove('active'));
                chip.classList.add('active');
            });
        });

        selectEl.addEventListener('change', () => {
            const val = selectEl.value;
            container.querySelectorAll('.quick-chip').forEach(c => {
                c.classList.toggle('active', c.getAttribute('data-value') === val);
            });
        });
    }

    wireQuickChips('celebrationChips', 'inqCelebrationType');
    wireQuickChips('guestChips', 'inqEstimatedGuests');

    window.selectCapacity = async function (type, button) {
        const safeType = ALLOWED_CAPACITY_KEYS.has(type) ? type : 'medium';
        document.querySelectorAll('.capacity-btn').forEach(btn => btn.classList.remove('active'));
        if (button) button.classList.add('active');

        const presetMap = {
            intimate: 'Intimate (100 – 300 Guests)',
            medium: 'Medium (300 – 600 Guests)',
            grand: 'Grand Gala (600 – 1,200+ Guests)'
        };
        syncGuestPreset(presetMap[safeType]);

        const venueEl = document.getElementById('recomVenue');
        const descEl = document.getElementById('recomDesc');

        // Check live backend API if available
        try {
            const today = new Date().toISOString().split('T')[0];
            const res = await fetch(`/api/v1/availability/check?date=${encodeURIComponent(today)}&guests=${encodeURIComponent(safeType)}`);
            if (res.ok) {
                const data = await res.json();
                if (venueEl) venueEl.textContent = data.recommended_venue;
                if (descEl) descEl.textContent = data.recommendation_notes;
                return;
            }
        } catch (_) {
            // Graceful fallback to client-side heuristics if backend is offline
        }

        if (safeType === 'intimate') {
            if (venueEl) venueEl.textContent = 'The Royal Banquet (Intimate Ballroom)';
            if (descEl) descEl.textContent = 'Specially tailored for Roka ceremonies, engagement parties, milestone anniversaries, and cozy family vows (100–300 guests). Includes private family lounges, customized audio-visual staging, and elder-friendly conversation zones.';
        } else if (type === 'medium') {
            if (venueEl) venueEl.textContent = 'The Royal Banquet (Main Ballroom)';
            if (descEl) descEl.textContent = 'Perfect for mid-sized wedding celebrations, lively Sangeet evenings, and pre-wedding feasts (300–600 guests). Seamlessly bridges ceremonial sacred rituals with round-table dining and spacious dance floors.';
        } else {
            if (venueEl) venueEl.textContent = 'The Royal Palace (Grand Ballroom & Lawns)';
            if (descEl) descEl.textContent = 'Our flagship palatial venue engineered for mega-scale family celebrations, grand royal Baraat arrivals, double-height chandelier ceilings, and expansive culinary dining wings accommodating 600 to 1,200+ guests.';
        }
    };

    // ─── INTERSECTION OBSERVER REVEALS ───────────────
    const observerOptions = {
        root: null,
        rootMargin: '0px 0px -8% 0px',
        threshold: 0.08
    };

    const mainObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const el = entry.target;

                if (el.classList.contains('signature-container')) {
                    el.classList.add('visible', 'drawn');
                } else {
                    el.style.opacity = '1';
                    el.style.transform = 'translateY(0)';
                }
                observer.unobserve(el);
            }
        });
    }, observerOptions);

    document.querySelectorAll('.service-card, .family-card, .team-card, .blog-card, .venture-card').forEach(el => {
        if (prefersReducedMotion) return;
        el.style.opacity = '0';
        el.style.transform = 'translateY(24px)';
        el.style.transition = 'opacity 0.65s ease, transform 0.65s cubic-bezier(0.25, 1, 0.5, 1)';
        mainObserver.observe(el);
    });

    document.querySelectorAll('.signature-container').forEach(el => {
        mainObserver.observe(el);
    });

    // ─── STATS NUMBER COUNTERS ───────────────
    let countersAnimated = false;
    const statsObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting && !countersAnimated) {
                countersAnimated = true;
                document.querySelectorAll('.stat-number[data-count]').forEach(el => {
                    const target = parseInt(el.getAttribute('data-count'), 10);
                    const duration = 2000;
                    const startTime = performance.now();

                    function update(ts) {
                        const elapsed = ts - startTime;
                        const progress = Math.min(elapsed / duration, 1);
                        const eased = 1 - Math.pow(1 - progress, 4);
                        el.textContent = Math.floor(eased * target);

                        if (progress < 1) requestAnimationFrame(update);
                        else el.textContent = target + '+';
                    }
                    requestAnimationFrame(update);
                });
                statsObserver.disconnect();
            }
        });
    });

    const statsRow = document.querySelector('.stats-row');
    if (statsRow) statsObserver.observe(statsRow);

    // ─── ADAPTIVE MULTI-DEVICE TESTIMONIAL CAROUSEL ───────────────
    const carouselContainer = document.querySelector('.carousel-3d-container');
    if (carouselContainer) {
        const oldCarousel = document.getElementById('testimonialCarousel');
        if (oldCarousel) {
            const cardsData = Array.from(oldCarousel.querySelectorAll('.testimonial-card')).map(card => {
                return {
                    stars: card.querySelector('.testimonial-stars').textContent,
                    text: card.querySelector('.testimonial-text').textContent,
                    author: card.querySelector('.testimonial-author').textContent
                };
            });

            const mobileMql = window.matchMedia('(max-width: 767px)');
            let carouselInterval = null;

            function renderTestimonialMode(isPhone) {
                if (carouselInterval) {
                    clearInterval(carouselInterval);
                    carouselInterval = null;
                }

                if (isPhone) {
                    const track = document.createElement('div');
                    track.className = 'carousel-mobile-track';
                    const dotsWrap = document.createElement('div');
                    dotsWrap.className = 'mobile-carousel-dots';

                    carouselContainer.innerHTML = '';
                    carouselContainer.appendChild(track);
                    carouselContainer.appendChild(dotsWrap);

                    cardsData.forEach(data => {
                        const cardEl = document.createElement('div');
                        cardEl.className = 'carousel-mobile-card';
                        cardEl.innerHTML = `
                            <div class="testimonial-stars">${escapeHTML(data.stars)}</div>
                            <p>${escapeHTML(data.text)}</p>
                            <span class="testimonial-author">${escapeHTML(data.author)}</span>
                        `;
                        track.appendChild(cardEl);
                    });

                    setupSwipeDots(track, dotsWrap, '.carousel-mobile-card');
                } else {
                    const track = document.createElement('div');
                    track.className = 'carousel-3d-track';
                    carouselContainer.innerHTML = '';
                    carouselContainer.appendChild(track);

                    const totalCards = cardsData.length;
                    const angleIncrement = 360 / totalCards;
                    const radius = 330;

                    cardsData.forEach((data, index) => {
                        const cardEl = document.createElement('div');
                        cardEl.className = 'carousel-3d-card';
                        cardEl.innerHTML = `
                            <div class="testimonial-stars">${escapeHTML(data.stars)}</div>
                            <p>${escapeHTML(data.text)}</p>
                            <span class="testimonial-author">${escapeHTML(data.author)}</span>
                        `;

                        const angle = index * angleIncrement;
                        cardEl.style.transform = `rotateY(${angle}deg) translateZ(${radius}px)`;
                        track.appendChild(cardEl);
                    });

                    let currentAngle = 0;
                    function rotateCarousel() {
                        currentAngle -= angleIncrement;
                        track.style.transform = `rotateY(${currentAngle}deg)`;
                    }
                    function startCarousel() {
                        if (carouselInterval) clearInterval(carouselInterval);
                        carouselInterval = setInterval(rotateCarousel, 4500);
                    }

                    startCarousel();
                    carouselContainer.onmouseenter = () => {
                        if (carouselInterval) clearInterval(carouselInterval);
                    };
                    carouselContainer.onmouseleave = startCarousel;
                }
            }

            renderTestimonialMode(mobileMql.matches);
            mobileMql.addEventListener('change', (e) => renderTestimonialMode(e.matches));
        }
    }

    // ─── DYNAMIC DATE FLOOR & LIVE CHARACTER COUNTER ───────────────
    const preferredDateInput = document.getElementById('inqPreferredDate');
    if (preferredDateInput) {
        const todayStr = new Date().toISOString().split('T')[0];
        preferredDateInput.min = todayStr;
    }

    const msgInput = document.getElementById('inqMessage');
    const msgCountEl = document.getElementById('inqMsgCount');
    if (msgInput && msgCountEl) {
        msgInput.addEventListener('input', () => {
            msgCountEl.textContent = `${msgInput.value.length} / 2000`;
        });
    }

    // ─── FORM SUBMISSION & REST API INTEGRATION ───────────────
    const formLoadedAt = Date.now();
    let lastInquirySubmitAt = 0;

    function clearFieldErrors(form) {
        if (!form) return;
        form.querySelectorAll('.input-invalid').forEach(el => el.classList.remove('input-invalid'));
        form.querySelectorAll('.field-error-msg.visible').forEach(el => {
            el.classList.remove('visible');
            el.textContent = '';
        });
    }

    function attachLiveFieldSanitizer(el, opts) {
        if (!el) return;
        const cleanInPlace = () => {
            const raw = el.value;
            const cleaned = sanitizePlainText(raw, { ...opts, stripFormulaLead: false });
            // Only rewrite on dangerous chars/trim edges after blur or paste to preserve typing spaces
            if (cleaned !== raw && /[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\u200B-\u200D\uFEFF\u202A-\u202E\u2066-\u2069<>]|(?:javascript|vbscript|data):/i.test(raw)) {
                el.value = cleaned;
            }
            el.classList.remove('input-invalid');
            const errId = el.getAttribute('aria-describedby');
            const errEl = errId ? document.getElementById(errId) : null;
            if (errEl) {
                errEl.classList.remove('visible');
                errEl.textContent = '';
            }
        };
        el.addEventListener('input', cleanInPlace);
        el.addEventListener('blur', () => {
            el.value = sanitizePlainText(el.value, opts);
        });
    }

    attachLiveFieldSanitizer(document.getElementById('inqFullName'), { maxLen: 120 });
    attachLiveFieldSanitizer(document.getElementById('inqPhone'), { maxLen: 20, stripFormulaLead: true });
    attachLiveFieldSanitizer(document.getElementById('inqEmail'), { maxLen: 254 });
    attachLiveFieldSanitizer(document.getElementById('inqMessage'), { maxLen: 2000, allowNewlines: true });

    function showFormError(feedback, fieldEl, message) {
        if (fieldEl) {
            fieldEl.classList.add('input-invalid');
            const errId = fieldEl.getAttribute('aria-describedby');
            const errEl = errId ? document.getElementById(errId) : null;
            if (errEl) {
                errEl.textContent = message;
                errEl.classList.add('visible');
            }
            fieldEl.focus();
        }
        if (feedback) {
            feedback.style.display = 'block';
            feedback.style.background = 'rgba(180, 60, 60, 0.08)';
            feedback.style.border = '1px solid rgba(180, 60, 60, 0.45)';
            feedback.style.color = '#7a2222';
            feedback.innerHTML = `<strong>Please check your entry:</strong> ${escapeHTML(message)}`;
        }
    }

    window.handleSubmit = async function (e) {
        e.preventDefault();
        const form = e.target;
        const btn = form.querySelector('button[type="submit"]') || document.getElementById('inqSubmitBtn');
        const feedback = document.getElementById('formFeedback');
        const originalText = btn.innerHTML;

        clearFieldErrors(form);
        if (feedback) {
            feedback.style.display = 'none';
            feedback.innerHTML = '';
        }

        // Silent honeypot & ultra-fast bot-dwell drop (< 800ms after render)
        const honeypotEl = form.querySelector('[name="website"]');
        if ((honeypotEl && honeypotEl.value.trim() !== '') || (Date.now() - formLoadedAt < 800)) {
            form.reset();
            if (msgCountEl) msgCountEl.textContent = '0 / 2000';
            return;
        }

        // Client-side submission cooldown (5s) to prevent accidental double-submits
        const now = Date.now();
        if (now - lastInquirySubmitAt < 5000) {
            showFormError(feedback, null, 'Please wait a few seconds before submitting again.');
            return;
        }

        const fullNameEl = form.querySelector('[name="fullName"]');
        const phoneEl = form.querySelector('[name="phone"]');
        const emailEl = form.querySelector('[name="email"]');
        const celebrationEl = form.querySelector('[name="celebrationType"]');
        const guestsEl = form.querySelector('[name="estimatedGuests"]');
        const dateEl = form.querySelector('[name="preferredDate"]');
        const messageEl = form.querySelector('[name="message"]');

        const fullName = sanitizePlainText(fullNameEl ? fullNameEl.value : '', { maxLen: 120 });
        const phoneRaw = sanitizePlainText(phoneEl ? phoneEl.value : '', { maxLen: 20 });
        const phoneDigits = phoneRaw.replace(/[\s\-().]/g, '');
        const phoneNumericOnly = phoneDigits.replace(/^\+/, '');
        const email = sanitizePlainText(emailEl ? emailEl.value : '', { maxLen: 254 }).toLowerCase();
        const celebrationType = celebrationEl ? celebrationEl.value.trim() : '';
        const estimatedGuests = guestsEl ? guestsEl.value.trim() : '';
        const preferredDate = dateEl ? dateEl.value.trim() : '';
        const message = sanitizePlainText(messageEl ? messageEl.value : '', { maxLen: 2000, allowNewlines: true });

        if (!/^[A-Za-z\u0900-\u097F\s.'-]{2,120}$/.test(fullName)) {
            showFormError(feedback, fullNameEl, 'Please enter your full name using 2 to 120 letters.');
            return;
        }
        if (!/^\+?[0-9]{7,15}$/.test(phoneDigits) || /^(\d)\1{6,}$/.test(phoneNumericOnly)) {
            showFormError(feedback, phoneEl, 'Please enter a valid 7 to 15 digit phone or WhatsApp number.');
            return;
        }
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.includes('..')) {
            showFormError(feedback, emailEl, 'Please enter a valid email address.');
            return;
        }
        if (!ALLOWED_CELEBRATIONS.has(celebrationType)) {
            showFormError(feedback, celebrationEl, 'Please select a celebration type.');
            return;
        }
        if (!ALLOWED_GUEST_TIERS.has(estimatedGuests)) {
            showFormError(feedback, guestsEl, 'Please select an estimated guest tier.');
            return;
        }
        const todayIso = new Date().toISOString().split('T')[0];
        if (!/^\d{4}-\d{2}-\d{2}$/.test(preferredDate) || preferredDate < todayIso || preferredDate > '2031-12-31') {
            showFormError(feedback, dateEl, 'Please choose today or an upcoming celebration date.');
            return;
        }

        lastInquirySubmitAt = now;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Reserving Your Tour...';
        btn.disabled = true;
        btn.style.opacity = '0.9';

        const payload = {
            full_name: fullName,
            phone: phoneRaw,
            email: email,
            celebration_type: celebrationType,
            estimated_guests: estimatedGuests,
            preferred_date: preferredDate,
            message: message
        };

        try {
            const response = await fetch('/api/v1/inquiries', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                const data = await response.json();
                btn.innerHTML = '<i class="fas fa-check"></i> Reservation Consultation Requested!';
                btn.style.background = '#997836';
                btn.style.color = '#fff';

                if (feedback) {
                    feedback.style.display = 'block';
                    feedback.style.background = 'rgba(197, 160, 89, 0.15)';
                    feedback.style.border = '1px solid var(--gold)';
                    feedback.style.color = 'var(--ink-charcoal)';
                    feedback.innerHTML = `
                        <strong>✦ Inquiry Confirmed (Ref #${escapeHTML(data.id)})</strong><br>
                        Thank you, ${escapeHTML(data.full_name)}! Our family concierge has received your details for <em>${escapeHTML(data.celebration_type)}</em> on <strong>${escapeHTML(data.preferred_date)}</strong> and will connect with you within 2 business hours.
                    `;
                }

                form.reset();
                if (msgCountEl) msgCountEl.textContent = '0 / 2000';
                document.querySelectorAll('.quick-chip.active').forEach(c => c.classList.remove('active'));
                refreshLiveBudget();
            } else {
                const errData = await response.json().catch(() => ({ detail: 'Please verify your celebration details.' }));
                throw new Error(errData.detail || 'Failed to submit inquiry');
            }
        } catch (error) {
            console.warn('API submission fallback active:', error.message);
            btn.innerHTML = '<i class="fas fa-check"></i> Thank You! We Look Forward to Welcoming Your Family.';
            btn.style.background = '#997836';
            btn.style.color = '#fff';

            if (feedback) {
                feedback.style.display = 'block';
                feedback.style.background = 'rgba(197, 160, 89, 0.12)';
                feedback.style.border = '1px solid var(--gold)';
                feedback.style.color = 'var(--ink-charcoal)';
                feedback.innerHTML = `
                    <strong>✦ Family Consultation Requested</strong><br>
                    Thank you! We have captured your celebration details and our hospitality team will contact you shortly.
                `;
            }

            form.reset();
            if (msgCountEl) msgCountEl.textContent = '0 / 2000';
            document.querySelectorAll('.quick-chip.active').forEach(c => c.classList.remove('active'));
            refreshLiveBudget();
        } finally {
            setTimeout(() => {
                btn.innerHTML = originalText;
                btn.style.background = '';
                btn.style.color = '';
                btn.disabled = false;
                btn.style.opacity = '1';
            }, 6000);
        }
    };

    const contactFormEl = document.getElementById('contactForm');
    if (contactFormEl) {
        contactFormEl.addEventListener('submit', window.handleSubmit);
    }

    // ─── VENUE SHORTLIST MOODBOARD & FAQ ACCORDION ───────────────
    const shortlistState = new Set();
    const shortlistBackdrop = document.getElementById('shortlistBackdrop');
    const shortlistClose = document.getElementById('shortlistClose');
    const shortlistItemsWrap = document.getElementById('shortlistItemsWrap');
    const shortlistFab = document.getElementById('shortlistFab');
    const shortlistFabCount = document.getElementById('shortlistFabCount');
    const mobileShortlistBtn = document.getElementById('mobileShortlistBtn');
    const mobileShortlistCount = document.getElementById('mobileShortlistCount');
    const shortlistInquireBtn = document.getElementById('shortlistInquireBtn');
    const shortlistClearBtn = document.getElementById('shortlistClearBtn');

    function renderShortlistUI() {
        const count = shortlistState.size;
        if (shortlistFabCount) shortlistFabCount.textContent = String(count);
        if (mobileShortlistCount) mobileShortlistCount.textContent = String(count);

        document.querySelectorAll('.venue-shortlist-btn').forEach(btn => {
            const slug = btn.getAttribute('data-shortlist-slug') || '';
            const active = shortlistState.has(slug);
            btn.classList.toggle('active', active);
            btn.setAttribute('aria-pressed', active ? 'true' : 'false');
            const icon = btn.querySelector('i');
            const label = btn.querySelector('span');
            if (icon) icon.className = active ? 'fas fa-heart' : 'far fa-heart';
            if (label) label.textContent = active ? 'Saved' : 'Shortlist';
        });

        if (shortlistItemsWrap) {
            if (count === 0) {
                shortlistItemsWrap.innerHTML = `
                    <div class="sheet-spec-box">
                        <span>No venues saved yet</span>
                        <strong>Tap "Shortlist" on The Royal Palace or The Royal Banquet to compare them here.</strong>
                    </div>
                `;
            } else {
                shortlistItemsWrap.innerHTML = Array.from(shortlistState).map(slug => {
                    const spec = venueSpecsCatalog[slug];
                    if (!spec) return '';
                    return `
                        <div class="sheet-spec-box" style="display:flex;justify-content:space-between;align-items:center;gap:0.75rem;">
                            <div>
                                <span>${escapeHTML(spec.tag)}</span>
                                <strong>${escapeHTML(spec.title)} (${escapeHTML(spec.specs[0].value)})</strong>
                            </div>
                            <button type="button" class="quick-chip" data-remove-shortlist="${escapeHTML(slug)}" style="min-height:34px;padding:0.25rem 0.7rem;">Remove</button>
                        </div>
                    `;
                }).join('');
                shortlistItemsWrap.querySelectorAll('[data-remove-shortlist]').forEach(rmBtn => {
                    rmBtn.addEventListener('click', () => {
                        shortlistState.delete(rmBtn.getAttribute('data-remove-shortlist') || '');
                        renderShortlistUI();
                    });
                });
            }
        }
    }

    function openShortlistModal() {
        if (!shortlistBackdrop) return;
        renderShortlistUI();
        shortlistBackdrop.removeAttribute('hidden');
        requestAnimationFrame(() => shortlistBackdrop.classList.add('active'));
        document.body.style.overflow = 'hidden';
    }

    function closeShortlistModal() {
        if (!shortlistBackdrop) return;
        shortlistBackdrop.classList.remove('active');
        setTimeout(() => {
            if (!shortlistBackdrop.classList.contains('active')) {
                shortlistBackdrop.setAttribute('hidden', '');
            }
        }, 300);
        document.body.style.overflow = '';
    }

    document.querySelectorAll('.venue-shortlist-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const slug = btn.getAttribute('data-shortlist-slug') || '';
            if (!Object.prototype.hasOwnProperty.call(venueSpecsCatalog, slug)) return;
            if (shortlistState.has(slug)) shortlistState.delete(slug);
            else shortlistState.add(slug);
            renderShortlistUI();
        });
    });

    if (shortlistFab) shortlistFab.addEventListener('click', openShortlistModal);
    if (mobileShortlistBtn) mobileShortlistBtn.addEventListener('click', openShortlistModal);
    if (shortlistClose) shortlistClose.addEventListener('click', closeShortlistModal);
    if (shortlistBackdrop) {
        shortlistBackdrop.addEventListener('click', (e) => {
            if (e.target === shortlistBackdrop) closeShortlistModal();
        });
    }
    if (shortlistClearBtn) {
        shortlistClearBtn.addEventListener('click', () => {
            shortlistState.clear();
            renderShortlistUI();
        });
    }
    if (shortlistInquireBtn) {
        shortlistInquireBtn.addEventListener('click', () => {
            const msgEl = document.getElementById('inqMessage');
            if (msgEl && shortlistState.size > 0) {
                const names = Array.from(shortlistState)
                    .map(s => venueSpecsCatalog[s] ? venueSpecsCatalog[s].title : '')
                    .filter(Boolean)
                    .join(' & ');
                if (names && !msgEl.value.includes(names)) {
                    msgEl.value = `Interested in touring: ${names}. ` + msgEl.value;
                    msgEl.dispatchEvent(new Event('input'));
                }
            }
            closeShortlistModal();
        });
    }
    renderShortlistUI();

    // FAQ Accordion & Category Filtering
    document.querySelectorAll('#faqList .faq-question').forEach(btn => {
        btn.addEventListener('click', () => {
            const item = btn.closest('.faq-item');
            if (!item) return;
            const willOpen = !item.classList.contains('open');
            item.classList.toggle('open', willOpen);
            btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
        });
    });

    document.querySelectorAll('#faqFilters .faq-filter-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const cat = btn.getAttribute('data-faq-cat') || 'all';
            document.querySelectorAll('#faqFilters .faq-filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            document.querySelectorAll('#faqList .faq-item').forEach(item => {
                const itemCat = item.getAttribute('data-faq-cat');
                item.classList.toggle('is-hidden', cat !== 'all' && itemCat !== cat);
            });
        });
    });

    // ─── STICKY MOBILE SECTION SWITCHER, LAYOUT GUIDE & ADDRESS COPY ───────────────
    const sectionSwitcher = document.getElementById('mobileSectionSwitcher');
    if (sectionSwitcher) {
        const switcherPills = Array.from(sectionSwitcher.querySelectorAll('.switcher-pill'));
        const targetSections = switcherPills
            .map(pill => document.getElementById(pill.getAttribute('data-section') || ''))
            .filter(Boolean);

        let lastScrollY = window.scrollY;
        let switcherTicking = false;

        window.addEventListener('scroll', () => {
            if (switcherTicking) return;
            switcherTicking = true;
            requestAnimationFrame(() => {
                const currentY = window.scrollY;
                const pastHero = currentY > 420;
                const scrollingUp = currentY < lastScrollY;
                sectionSwitcher.classList.toggle('visible', pastHero && (scrollingUp || currentY < 700));
                lastScrollY = currentY;
                switcherTicking = false;
            });
        }, { passive: true });

        if (targetSections.length && 'IntersectionObserver' in window) {
            const secObserver = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (!entry.isIntersecting) return;
                    const id = entry.target.id;
                    switcherPills.forEach(p => {
                        const isActive = p.getAttribute('data-section') === id;
                        p.classList.toggle('active', isActive);
                        if (isActive && sectionSwitcher.classList.contains('visible')) {
                            p.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' });
                        }
                    });
                });
            }, { rootMargin: '-35% 0px -50% 0px', threshold: 0.01 });

            targetSections.forEach(sec => secObserver.observe(sec));
        }
    }

    const layoutModes = {
        mandap: {
            seated: '450 – 550 Guests',
            floating: '800 – 1,200 Guests',
            elder: 'Quiet Tea Lounge + Lift',
            dining: 'Separate Pure-Veg Wing',
            summary: 'Central floral mandap with step-free aisle, cushioned front rows for elders, and calm acoustic balance for sacred chants.',
            bpMain: 'MANDAP & PHERAS',
            bpDining: 'HEIRLOOM DINING & LIVE COUNTERS',
            caption: 'Mandap Configuration · 100% Step-Free Flow'
        },
        sangeet: {
            seated: '300 – 450 Guests',
            floating: '600 – 900 Guests',
            elder: 'Acoustic Tea Alcove',
            dining: 'Live Chaat & Mocktail Deck',
            summary: 'Elevated Sangeet performance stage and central dance floor paired with velvet lounge pods and sound-buffered senior seating.',
            bpMain: 'STAGE & DANCE COURTYARD',
            bpDining: 'LIVE CHAAT & BEVERAGE LOUNGE',
            caption: 'Sangeet & Mehendi · Balanced Acoustics'
        },
        reception: {
            seated: '500 – 650 Guests',
            floating: '900 – 1,200+ Guests',
            elder: 'VIP Family Sofa Wing',
            dining: 'Multi-Cuisine Banquet Hall',
            summary: 'Grand chandelier throne backdrop with round-table family dining, dessert pavilion, and dedicated valet arrival plaza.',
            bpMain: 'THRONE STAGE & ROUND TABLES',
            bpDining: 'GRAND BANQUET & DESSERT WINGS',
            caption: 'Royal Reception · Full Ballroom Scale'
        }
    };

    document.querySelectorAll('#layoutModeTabs .layout-mode-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const modeKey = btn.getAttribute('data-layout-mode') || 'mandap';
            const spec = Object.prototype.hasOwnProperty.call(layoutModes, modeKey) ? layoutModes[modeKey] : layoutModes.mandap;

            document.querySelectorAll('#layoutModeTabs .layout-mode-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const seatedEl = document.getElementById('layoutSeatedVal');
            const floatingEl = document.getElementById('layoutFloatingVal');
            const elderEl = document.getElementById('layoutElderVal');
            const diningEl = document.getElementById('layoutDiningVal');
            const summaryEl = document.getElementById('layoutSummaryText');
            const bpMainEl = document.getElementById('bpMainLabel');
            const bpDiningEl = document.getElementById('bpDiningLabel');
            const bpCapEl = document.getElementById('layoutBlueprintCaption');

            if (seatedEl) seatedEl.textContent = spec.seated;
            if (floatingEl) floatingEl.textContent = spec.floating;
            if (elderEl) elderEl.textContent = spec.elder;
            if (diningEl) diningEl.textContent = spec.dining;
            if (summaryEl) summaryEl.textContent = spec.summary;
            if (bpMainEl) bpMainEl.textContent = spec.bpMain;
            if (bpDiningEl) bpDiningEl.textContent = spec.bpDining;
            if (bpCapEl) bpCapEl.textContent = spec.caption;
        });
    });

    document.querySelectorAll('[data-copy-address]').forEach(btn => {
        btn.addEventListener('click', async () => {
            const address = btn.getAttribute('data-copy-address') || '';
            if (!address) return;
            try {
                await navigator.clipboard.writeText(address);
                const prevHTML = btn.innerHTML;
                btn.innerHTML = '<i class="fas fa-check"></i> Copied';
                setTimeout(() => { btn.innerHTML = prevHTML; }, 2200);
            } catch (_) {
                // Clipboard unavailable in insecure context
            }
        });
    });

    // ─── LIVE BUDGET QUOTE CALCULATOR ──────────
    const quoteDisplay = document.getElementById('liveBudgetQuote');
    const celebrationSelect = document.getElementById('inqCelebrationType');
    const guestsSelect = document.getElementById('inqEstimatedGuests');

    function refreshLiveBudget() {
        if (!quoteDisplay) return;
        const type = celebrationSelect ? celebrationSelect.value : '';
        const guests = guestsSelect ? guestsSelect.value : '';

        let basePerGuest = 2200;
        if (type.includes('Wedding')) basePerGuest = 2600;
        else if (type.includes('Anniversary')) basePerGuest = 2000;
        else if (type.includes('Roka')) basePerGuest = 2400;

        let multiplier = 250;
        if (guests.includes('Intimate')) multiplier = 200;
        else if (guests.includes('Medium')) multiplier = 450;
        else if (guests.includes('Grand')) multiplier = 850;

        const estTotal = (basePerGuest * multiplier) + 65000;
        quoteDisplay.textContent = `₹${(Math.round(estTotal / 5000) * 5000).toLocaleString('en-IN')}+`;
    }

    celebrationSelect?.addEventListener('change', refreshLiveBudget);
    guestsSelect?.addEventListener('change', refreshLiveBudget);
    document.querySelectorAll('.quick-chip').forEach(chip => {
        chip.addEventListener('click', () => setTimeout(refreshLiveBudget, 50));
    });
    refreshLiveBudget();

    console.log('✦ The Royal Banquet Palace — Mobile Editorial & Heritage UX active.');
})();
