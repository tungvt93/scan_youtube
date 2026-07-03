import logging
import time
from apscheduler.schedulers.blocking import BlockingScheduler
from src.config import REGION_CODES, MAX_RESULTS_PER_REGION, CATEGORY_IDS
from src.youtube_client import YouTubeClient
from src.ai_analyzer import AIAnalyzer
from src.deep_search import run_deep_search
from src.database import SessionLocal
from src.repository import Repository
from src.ingestion import parse_video_data

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def pipeline_job():
    logger.info("=== STARTING PIPELINE JOB ===")
    
    # 1. Init clients
    try:
        yt_client = YouTubeClient()
        ai_analyzer = AIAnalyzer()
    except ValueError as e:
        logger.error(f"Initialization failed: {e}")
        return
        
    db = SessionLocal()
    repo = Repository(db)
    
    all_ai_keywords = set()

    # 2. Ingestion & AI Analysis
    for region in REGION_CODES:
        for cat_name, cat_id in CATEGORY_IDS.items():
            logger.info(f"Fetching trending for {region} - Category: {cat_name}")
            videos = yt_client.get_trending_videos(region, max_results=MAX_RESULTS_PER_REGION, category_id=cat_id)
            
            for v in videos:
                parsed = parse_video_data(v, region)
                
                # AI Analysis
                ai_result = ai_analyzer.analyze_video(parsed)
                parsed['ai_score'] = ai_result.get('score', 0)
                parsed['ai_summary'] = ai_result.get('summary', '')
                parsed['ai_keywords'] = ai_result.get('keywords', [])
                
                # Collect keywords for Deep Search
                for kw in parsed['ai_keywords']:
                    all_ai_keywords.add(kw)
                    
                # Upsert Channel
                repo.upsert_channel({
                    "id": parsed['channel_id'],
                    "title": parsed['channel_title'],
                    "subscriber_count": 0 # Would need another API call to get real count
                })
                
                # Upsert Video
                repo.upsert_video({
                    "id": parsed['video_id'],
                    "channel_id": parsed['channel_id'],
                    "title": parsed['title'],
                    "published_at": parsed['published_at'],
                    "views": parsed['views'],
                    "likes": parsed['likes'],
                    "comments": parsed['comments'],
                    "region": region,
                    "ai_score": parsed['ai_score'],
                    "ai_summary": parsed['ai_summary'],
                    "ai_keywords": parsed['ai_keywords']
                })

    # 3. Deep Search
    logger.info(f"Running deep search with {len(all_ai_keywords)} keywords...")
    # Limit to top 20 keywords to save quota for MVP
    keywords_list = list(all_ai_keywords)[:20] 
    
    deep_search_results = run_deep_search(keywords_list)
    
    # 4. Save Deep Search Results
    for v in deep_search_results:
        # Note: deep search results might not have a channel_id if not parsed properly
        # For this MVP, we skip inserting channels for deep search to save time,
        # or we could ensure `deep_search.py` returns channel_id. 
        # Since `channel_id` is required in Video model, we MUST extract it.
        # Let's assume we update `deep_search.py` or provide a dummy if missing.
        channel_id = v.get("channel_id", "UNKNOWN")
        
        repo.upsert_channel({
            "id": channel_id,
            "title": v.get("channel_title", "Unknown"),
            "subscriber_count": 0
        })
        
        repo.upsert_video({
            "id": v['video_id'],
            "channel_id": channel_id,
            "title": v['title'],
            "published_at": v.get('published_at'),
            "views": v.get('views', 0),
            "likes": v.get('likes', 0),
            "comments": v.get('comments', 0),
            "region": "Global",
            "search_keyword": v.get('search_keyword')
        })

    db.close()
    logger.info("=== PIPELINE JOB COMPLETED ===")

def start_scheduler():
    scheduler = BlockingScheduler()
    # Run every 12 hours
    scheduler.add_job(pipeline_job, 'interval', hours=12)
    logger.info("Scheduler started. Pipeline will run every 12 hours. Press Ctrl+C to exit.")
    
    # Optional: Run once immediately upon start
    pipeline_job()
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")

if __name__ == "__main__":
    start_scheduler()
