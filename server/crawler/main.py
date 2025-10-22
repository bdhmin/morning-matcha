"""
Main crawler logic
"""
import os
import yaml
import asyncio
from datetime import datetime
from typing import List, Dict
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import select

from models.database import AsyncSessionLocal, Article, CrawlLog
from ai.curator import AIcurator


async def load_config():
    """Load interests configuration"""
    config_path = os.path.join(os.path.dirname(__file__), "../config/interests.yaml")
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


async def fetch_url(url: str, timeout: int = 30) -> str:
    """Fetch HTML content from URL"""
    async with httpx.AsyncClient(follow_redirects=True) as client:
        response = await client.get(url, timeout=timeout)
        response.raise_for_status()
        return response.text


async def crawl_hacker_news() -> List[Dict]:
    """Crawl Hacker News front page"""
    print("📰 Crawling Hacker News...")
    articles = []
    
    try:
        html = await fetch_url("https://news.ycombinator.com")
        soup = BeautifulSoup(html, 'html.parser')
        
        # HN has a specific structure
        story_links = soup.select('.titleline > a')
        
        for link in story_links[:30]:  # Top 30 stories
            href = link.get('href', '')
            title = link.text.strip()
            
            # Skip if no valid URL
            if not href or href.startswith('item?'):
                continue
            
            # Make relative URLs absolute
            if href.startswith('/'):
                href = f"https://news.ycombinator.com{href}"
            
            articles.append({
                'url': href,
                'title': title,
                'source': 'Hacker News',
                'published_at': datetime.utcnow()
            })
    
    except Exception as e:
        print(f"❌ Error crawling Hacker News: {e}")
    
    return articles


async def crawl_lobsters() -> List[Dict]:
    """Crawl Lobste.rs"""
    print("🦞 Crawling Lobste.rs...")
    articles = []
    
    try:
        html = await fetch_url("https://lobste.rs")
        soup = BeautifulSoup(html, 'html.parser')
        
        # Lobsters structure
        story_links = soup.select('.u-url')
        
        for link in story_links[:30]:
            href = link.get('href', '')
            title = link.text.strip()
            
            if not href:
                continue
            
            articles.append({
                'url': href,
                'title': title,
                'source': 'Lobste.rs',
                'published_at': datetime.utcnow()
            })
    
    except Exception as e:
        print(f"❌ Error crawling Lobste.rs: {e}")
    
    return articles


async def crawl_all_sources(config: Dict) -> List[Dict]:
    """Crawl all configured sources"""
    all_articles = []
    
    # Crawl predefined sources
    sources = config.get('sources', [])
    
    for source in sources:
        url = source.get('url', '')
        
        if 'news.ycombinator.com' in url:
            articles = await crawl_hacker_news()
            all_articles.extend(articles)
        elif 'lobste.rs' in url:
            articles = await crawl_lobsters()
            all_articles.extend(articles)
        # Add more source handlers here
    
    print(f"📊 Total articles found: {len(all_articles)}")
    return all_articles


async def article_exists(url: str, db) -> bool:
    """Check if article already exists in database"""
    result = await db.execute(
        select(Article).where(Article.url == url)
    )
    return result.scalar_one_or_none() is not None


async def save_articles(articles: List[Dict], curator: AIcurator, db):
    """Save articles to database with AI curation"""
    added_count = 0
    
    for article_data in articles:
        # Skip if already exists
        if await article_exists(article_data['url'], db):
            continue
        
        print(f"🤖 Curating: {article_data['title'][:60]}...")
        
        # AI curation
        curation = await curator.curate_article(article_data)
        
        # Skip if relevance score is too low
        if curation['relevance_score'] < 60:
            print(f"⏭️  Skipped (score: {curation['relevance_score']})")
            continue
        
        # Create article
        article = Article(
            url=article_data['url'],
            title=article_data['title'],
            source=article_data['source'],
            published_at=article_data.get('published_at'),
            relevance_score=curation['relevance_score'],
            summary=curation.get('summary'),
            key_takeaways=curation.get('key_takeaways'),
            topics=curation.get('topics')
        )
        
        db.add(article)
        added_count += 1
        print(f"✅ Added (score: {curation['relevance_score']})")
    
    await db.commit()
    return added_count


async def run_crawler():
    """Main crawler function"""
    print("\n" + "="*50)
    print("🍵 Morning Matcha Crawler Starting")
    print("="*50 + "\n")
    
    start_time = datetime.utcnow()
    
    async with AsyncSessionLocal() as db:
        # Create crawl log
        log = CrawlLog(
            source="all",
            started_at=start_time,
            status="running"
        )
        db.add(log)
        await db.commit()
        
        try:
            # Load config
            config = await load_config()
            
            # Initialize AI curator
            curator = AIcurator(config)
            
            # Crawl all sources
            articles = await crawl_all_sources(config)
            log.articles_found = len(articles)
            
            # Save and curate articles
            added_count = await save_articles(articles, curator, db)
            log.articles_added = added_count
            
            # Update log
            log.completed_at = datetime.utcnow()
            log.status = "success"
            await db.commit()
            
            print(f"\n✨ Crawler completed!")
            print(f"   Found: {len(articles)} articles")
            print(f"   Added: {added_count} articles")
            print(f"   Duration: {(log.completed_at - start_time).seconds}s")
            
        except Exception as e:
            log.completed_at = datetime.utcnow()
            log.status = "failed"
            log.error_message = str(e)
            await db.commit()
            print(f"\n❌ Crawler failed: {e}")
            raise


async def run_crawler_now():
    """Run crawler immediately (for manual triggers)"""
    await run_crawler()

