"""
Background Jobs for Digital Krishi Officer
Handles scheduled tasks like daily metrics calculation
"""

import asyncio
import logging
from datetime import datetime, time, timezone
from motor.motor_asyncio import AsyncIOMotorClient
from analytics_service import AnalyticsService
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_daily_metrics_job(analytics_service: AnalyticsService):
    """
    Run daily metrics calculation job
    Should be executed once per day (typically at midnight)
    """
    try:
        logger.info("Starting daily metrics calculation job...")
        result = await analytics_service.calculate_daily_metrics()
        
        if result.get("status") == "success":
            logger.info(f"Daily metrics calculated successfully at {result.get('calculated_at')}")
        else:
            logger.error(f"Daily metrics calculation failed: {result.get('error')}")
        
        return result
    except Exception as e:
        logger.error(f"Error in daily metrics job: {str(e)}")
        return {"status": "error", "error": str(e)}


async def schedule_daily_job(analytics_service: AnalyticsService, target_hour: int = 0):
    """
    Schedule the daily metrics job to run at specified hour (default: midnight)
    
    Parameters:
    - analytics_service: AnalyticsService instance
    - target_hour: Hour of day (0-23) to run the job
    """
    logger.info(f"Daily metrics job scheduler started. Will run at {target_hour}:00 daily")
    
    while True:
        try:
            now = datetime.now(timezone.utc)
            
            # Calculate next run time
            target_time = now.replace(hour=target_hour, minute=0, second=0, microsecond=0)
            
            # If target time has passed today, schedule for tomorrow
            if now >= target_time:
                target_time = target_time.replace(day=target_time.day + 1)
            
            # Calculate sleep duration
            sleep_seconds = (target_time - now).total_seconds()
            
            logger.info(f"Next daily metrics calculation scheduled for {target_time.isoformat()}")
            logger.info(f"Sleeping for {sleep_seconds / 3600:.2f} hours")
            
            # Sleep until target time
            await asyncio.sleep(sleep_seconds)
            
            # Run the job
            await run_daily_metrics_job(analytics_service)
            
            # Sleep for 60 seconds to avoid running twice
            await asyncio.sleep(60)
            
        except Exception as e:
            logger.error(f"Error in job scheduler: {str(e)}")
            # Sleep for 1 hour on error before retrying
            await asyncio.sleep(3600)


async def run_hourly_cache_refresh(analytics_service: AnalyticsService):
    """
    Refresh frequently accessed analytics every hour
    """
    while True:
        try:
            logger.info("Running hourly cache refresh...")
            
            # Refresh key metrics (these have 1-hour TTL)
            await analytics_service.get_overview_metrics(days=7)
            await analytics_service.get_feedback_summary(days=7)
            
            logger.info("Hourly cache refresh completed")
            
            # Sleep for 1 hour
            await asyncio.sleep(3600)
            
        except Exception as e:
            logger.error(f"Error in hourly cache refresh: {str(e)}")
            await asyncio.sleep(3600)


async def start_background_jobs():
    """
    Start all background jobs
    This function should be called when the application starts
    """
    try:
        # Initialize database connection
        mongo_url = os.environ['MONGO_URL']
        client = AsyncIOMotorClient(mongo_url)
        db = client[os.environ['DB_NAME']]
        
        # Initialize analytics service
        analytics_service = AnalyticsService(db)
        
        logger.info("Starting background jobs...")
        
        # Run initial calculation
        await run_daily_metrics_job(analytics_service)
        
        # Create tasks for concurrent execution
        daily_job_task = asyncio.create_task(
            schedule_daily_job(analytics_service, target_hour=0)
        )
        
        hourly_refresh_task = asyncio.create_task(
            run_hourly_cache_refresh(analytics_service)
        )
        
        # Wait for both tasks (they run indefinitely)
        await asyncio.gather(daily_job_task, hourly_refresh_task)
        
    except Exception as e:
        logger.error(f"Error starting background jobs: {str(e)}")


if __name__ == "__main__":
    """
    Run background jobs as standalone process
    Usage: python background_jobs.py
    """
    logger.info("Starting background jobs process...")
    asyncio.run(start_background_jobs())
