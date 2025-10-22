"""
Background job scheduler
"""
import os
import asyncio
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

from crawler.main import run_crawler

load_dotenv()

scheduler = BackgroundScheduler()


def run_crawler_job():
    """Wrapper to run async crawler in sync context"""
    print("\n⏰ Scheduled crawler job starting...")
    asyncio.run(run_crawler())


def start_scheduler():
    """Start the background scheduler"""
    # Get cron schedule from env (default: 2 AM daily)
    cron_schedule = os.getenv("CRAWLER_SCHEDULE", "0 2 * * *")
    
    # Parse cron string (minute hour day month day_of_week)
    parts = cron_schedule.split()
    if len(parts) != 5:
        print(f"⚠️  Invalid cron schedule: {cron_schedule}, using default")
        parts = ["0", "2", "*", "*", "*"]
    
    minute, hour, day, month, day_of_week = parts
    
    # Add crawler job
    scheduler.add_job(
        run_crawler_job,
        trigger=CronTrigger(
            minute=minute,
            hour=hour,
            day=day,
            month=month,
            day_of_week=day_of_week
        ),
        id='crawler_job',
        name='Morning Matcha Crawler',
        replace_existing=True
    )
    
    # Start scheduler
    scheduler.start()
    
    print(f"📅 Crawler scheduled: {cron_schedule} (cron format)")
    print(f"   Next run: {scheduler.get_job('crawler_job').next_run_time}")


def shutdown_scheduler():
    """Shutdown the scheduler"""
    scheduler.shutdown()
    print("📅 Scheduler stopped")

