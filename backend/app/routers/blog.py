from __future__ import annotations

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database import get_db
from backend.app.models.entities import BlogPost
from backend.app.schemas.contracts import BlogPostResponseDTO
from backend.app.services.cache_service import public_read_cache

router = APIRouter(prefix="/blog", tags=["Wedding Insights & Guides"])


@router.get("", response_model=List[BlogPostResponseDTO], summary="List Wedding & Celebration Guides")
async def get_blog_posts(db: AsyncSession = Depends(get_db)):
    """Returns curated articles originally published on The Royal Banquet Palace portal."""
    cached = public_read_cache.get("blog:all")
    if cached is not None:
        return cached
    res = await db.execute(select(BlogPost).order_by(desc(BlogPost.created_at)))
    posts = [BlogPostResponseDTO.model_validate(p) for p in res.scalars().all()]
    public_read_cache.set("blog:all", posts)
    return posts


@router.get("/{slug}", response_model=BlogPostResponseDTO, summary="Get Article by Slug")
async def get_blog_post_by_slug(
    slug: str = Path(..., min_length=2, max_length=120, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$"),
    db: AsyncSession = Depends(get_db),
):
    """Retrieves full article content and metadata."""
    res = await db.execute(select(BlogPost).where(BlogPost.slug == slug))
    post = res.scalars().first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested article was not found."
        )
    return post
