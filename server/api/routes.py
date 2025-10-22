"""
API routes for Morning Matcha
"""
from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import get_db, Article, CrawlLog
from crawler.main import run_crawler_now

router = APIRouter()


@router.get("/articles")
async def get_articles(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    min_score: Optional[float] = Query(None, ge=0, le=100),
    unread_only: bool = Query(False),
    favorited_only: bool = Query(False),
    db: AsyncSession = Depends(get_db)
):
    """
    Get curated articles
    """
    query = select(Article).where(Article.is_archived == False)
    
    # Filters
    if min_score is not None:
        query = query.where(Article.relevance_score >= min_score)
    if unread_only:
        query = query.where(Article.is_read == False)
    if favorited_only:
        query = query.where(Article.is_favorited == True)
    
    # Order by relevance score and recency
    query = query.order_by(
        desc(Article.relevance_score),
        desc(Article.created_at)
    ).offset(skip).limit(limit)
    
    result = await db.execute(query)
    articles = result.scalars().all()
    
    return {
        "articles": [article.to_dict() for article in articles],
        "count": len(articles)
    }


@router.get("/articles/{article_id}")
async def get_article(
    article_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a single article by ID"""
    result = await db.execute(
        select(Article).where(Article.id == article_id)
    )
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    return article.to_dict()


@router.patch("/articles/{article_id}")
async def update_article(
    article_id: int,
    is_read: Optional[bool] = None,
    is_favorited: Optional[bool] = None,
    is_archived: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """Update article status (mark as read, favorite, archive)"""
    result = await db.execute(
        select(Article).where(Article.id == article_id)
    )
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    if is_read is not None:
        article.is_read = is_read
    if is_favorited is not None:
        article.is_favorited = is_favorited
    if is_archived is not None:
        article.is_archived = is_archived
    
    article.updated_at = datetime.utcnow()
    await db.commit()
    
    return article.to_dict()


@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get reading statistics"""
    # Total articles
    total_result = await db.execute(
        select(Article).where(Article.is_archived == False)
    )
    total = len(total_result.scalars().all())
    
    # Unread
    unread_result = await db.execute(
        select(Article).where(
            Article.is_archived == False,
            Article.is_read == False
        )
    )
    unread = len(unread_result.scalars().all())
    
    # Favorited
    favorited_result = await db.execute(
        select(Article).where(Article.is_favorited == True)
    )
    favorited = len(favorited_result.scalars().all())
    
    # Articles today
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_result = await db.execute(
        select(Article).where(Article.created_at >= today)
    )
    today_count = len(today_result.scalars().all())
    
    return {
        "total": total,
        "unread": unread,
        "favorited": favorited,
        "today": today_count
    }


@router.get("/crawl-logs")
async def get_crawl_logs(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db)
):
    """Get recent crawler logs"""
    result = await db.execute(
        select(CrawlLog)
        .order_by(desc(CrawlLog.started_at))
        .limit(limit)
    )
    logs = result.scalars().all()
    
    return {
        "logs": [log.to_dict() for log in logs]
    }


@router.post("/crawl/trigger")
async def trigger_crawl():
    """Manually trigger a crawler run"""
    try:
        await run_crawler_now()
        return {"status": "success", "message": "Crawler started"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

