import logging
from datetime import datetime, timedelta
from src.youtube_client import YouTubeClient
from src.ai_analyzer import AIAnalyzer
from src.repository import Repository
from src.database import SessionLocal
from src.ingestion import parse_video_data

logger = logging.getLogger(__name__)

def run_manual_scan(regions, categories, min_views, max_subs, days_ago, max_results_per_region=50, use_ai=False):
    """
    Manually scans trending videos for specific regions and categories, and filters by criteria.
    """
    yt_client = YouTubeClient()
    ai_analyzer = AIAnalyzer()
    db = SessionLocal()
    repo = Repository(db)
    
    cutoff_date = datetime.utcnow() - timedelta(days=days_ago)
    
    total_processed = 0
    total_saved = 0
    
    for region in regions:
        for cat_id in categories:
            logger.info(f"Manual scan for region {region} - Category ID: {cat_id}")
            videos = yt_client.get_trending_videos(region, max_results=max_results_per_region, category_id=cat_id)
            
            # 1. Parse and apply simple filters (views, published_at)
            filtered_videos = []
            for v in videos:
                parsed = parse_video_data(v, region)
                
                # View filter
                if parsed['views'] < min_views:
                    continue
                    
                # Date filter
                if parsed['published_at']:
                    pub_date = datetime.fromisoformat(parsed['published_at'].replace('Z', '+00:00'))
                    if pub_date.replace(tzinfo=None) < cutoff_date:
                        continue
                        
                filtered_videos.append(parsed)
                
            total_processed += len(filtered_videos)
            
            if not filtered_videos:
                continue
                
            # 2. Apply Subscribers filter
            # Get unique channel IDs
            channel_ids = list(set([v['channel_id'] for v in filtered_videos]))
            channel_stats = yt_client.get_channels_statistics(channel_ids)
            
            final_videos = []
            for v in filtered_videos:
                c_info = channel_stats.get(v['channel_id'], {})
                subs = c_info.get('subscriber_count', 0)
                if subs <= max_subs:
                    v['subscriber_count'] = subs
                    v['uploads_playlist'] = c_info.get('uploads_playlist', '')
                    final_videos.append(v)
                    
            # 2.5 Calculate Average Upload Interval for qualifying channels
            for v in final_videos:
                avg_interval_hours = None
                uploads_pl = v.get('uploads_playlist')
                if uploads_pl:
                    dates = yt_client.get_recent_upload_dates(uploads_pl, limit=10)
                    if len(dates) >= 2:
                        try:
                            # Sort dates descending (newest first)
                            dt_objects = sorted([datetime.fromisoformat(d.replace('Z', '+00:00')) for d in dates], reverse=True)
                            
                            # Time difference between newest and oldest in the list
                            diff = dt_objects[0] - dt_objects[-1]
                            
                            # Divide by (N-1) intervals
                            avg_interval_hours = diff.total_seconds() / 3600 / (len(dt_objects) - 1)
                        except Exception as e:
                            logger.error(f"Error calculating interval for {v['channel_id']}: {e}")
                            
                v['avg_upload_interval_hours'] = avg_interval_hours
                    
            # 3. AI Analysis & DB Saving
            for v in final_videos:
                if use_ai:
                    ai_result = ai_analyzer.analyze_video(v)
                    v['ai_score'] = ai_result.get('score', 0)
                    v['ai_summary'] = ai_result.get('summary', '')
                    v['ai_keywords'] = ai_result.get('keywords', [])
                else:
                    v['ai_score'] = 0
                    v['ai_summary'] = 'AI Disabled'
                    v['ai_keywords'] = []
                
                repo.upsert_channel({
                    "id": v['channel_id'],
                    "title": v['channel_title'],
                    "subscriber_count": v['subscriber_count'],
                    "avg_upload_interval_hours": v.get('avg_upload_interval_hours')
                })
                
                repo.upsert_video({
                    "id": v['video_id'],
                    "channel_id": v['channel_id'],
                    "title": v['title'],
                    "published_at": v['published_at'],
                    "views": v['views'],
                    "likes": v['likes'],
                    "comments": v['comments'],
                    "region": region,
                    "ai_score": v['ai_score'],
                    "ai_summary": v['ai_summary'],
                    "ai_keywords": v['ai_keywords'],
                    "search_keyword": "Manual Scan"
                })
                total_saved += 1
            
    db.close()
    return total_processed, total_saved
