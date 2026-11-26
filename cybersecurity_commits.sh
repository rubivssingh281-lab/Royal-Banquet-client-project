#!/bin/bash
# ==============================================================================
# The Royal Banquet Palace - Cybersecurity Improvements 3-Step Commit & Push
# ==============================================================================
set -e

cd /data/data/com.termux/files/home/Royal-Banquet-client-project

echo "=========================================================="
echo "✦ Committing Cybersecurity Improvements in 3 Steps"
echo "=========================================================="

# Ensure Git identity
if [ -z "$(git config user.name)" ]; then
    git config user.name "rubivssingh281-lab"
fi
if [ -z "$(git config user.email)" ]; then
    git config user.email "rubivssingh281-lab@users.noreply.github.com"
fi

# ─── STEP 1: Authentication & Cryptographic Hardening ─────────
echo "[1/3] Committing Step 1: Authentication & Cryptographic Hardening..."
git add backend/app/services/auth_service.py backend/app/config.py
git commit -m "fix(security): patch critical JWT signature bypass and harden password verification

- Eliminate insecure base64 fallback token decoding allowing unsigned forgery
- Enforce constant-time password verification via hmac.compare_digest
- Strip dangerous plaintext equality fallback comparison in auth service
- Add JWT issued-at (iat) and issuer (iss) claims with strict validation
- Restrict default token lifespan to 60 minutes"

# ─── STEP 2: Defense-in-Depth, Security Headers & Rate Limiting ─
echo "[2/3] Committing Step 2: Security Headers, Rate Limiting & Review Moderation..."
git add backend/app/services/rate_limiter.py \
        backend/app/routers/auth.py \
        backend/app/routers/inquiries.py \
        backend/app/routers/testimonials.py \
        backend/app/main.py
git commit -m "feat(security): implement security headers middleware, rate limiting, and review moderation

- Add HTTP security headers middleware (X-Content-Type-Options, X-Frame-Options, X-XSS-Protection, Referrer-Policy, Permissions-Policy)
- Implement sliding-window rate limiting on login (5/min) and inquiries (15/min)
- Restrict CORS origins allowlist and disallow wildcard origin with credentials
- Require administrative moderation for user review submissions to mitigate stored XSS"

# ─── STEP 3: Frontend DOM XSS Remediation & CSP ───────────────
echo "[3/3] Committing Step 3: Frontend DOM XSS Remediation & CSP..."
git add assets/js/main.js index.html cybersecurity_commits.sh
git commit -m "fix(frontend): remediate DOM XSS vulnerabilities and enforce client-side sanitization

- Implement defensive escapeHTML helper for user-supplied string data
- Remediate DOM XSS sink in dynamic form feedback confirmation
- Sanitize testimonial card contents before rendering into DOM
- Add strict browser security meta tags into index.html head"

echo "=========================================================="
echo "✔ All 3 commits successfully created!"
echo "✦ Pushing to origin main..."
echo "=========================================================="
git push origin main
echo "✔ Pushed to GitHub successfully!"
