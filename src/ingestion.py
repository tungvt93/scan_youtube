import os
import json
import logging
from datetime import datetime
from src.config import REGION_CODES, MAX_RESULTS_PER_REGION
from src.youtube_client import YouTubeClient

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def parse_video_data(video, region_code):
    """Parses raw video data into a simplified structure."""
    snippet = video.get('snippet', {})
    statistics = video.get('statistics', {})
    
    return {
        "video_id": video.get("id"),
        "region_code": region_code,
        "title": snippet.get("title"),
        "description": snippet.get("description"),
        "published_at": snippet.get("publishedAt"),
        "channel_id": snippet.get("channelId"),
        "channel_title": snippet.get("channelTitle"),
        "tags": snippet.get("tags", []),
        "category_id": snippet.get("categoryId"),
        "views": int(statistics.get("viewCount", 0)),
        "likes": int(statistics.get("likeCount", 0)),
        "comments": int(statistics.get("commentCount", 0)),
        "fetched_at": datetime.utcnow().isoformat()
    }

def main():
    logger.info("Starting YouTube Trending Ingestion...")
    try:
        client = YouTubeClient()
    except ValueError as e:
        logger.error(f"Failed to initialize YouTube Client: {e}")
        return

    all_trending_data = []

    for region in REGION_CODES:
        logger.info(f"Fetching trending videos for region: {region}")
        videos = client.get_trending_videos(region, MAX_RESULTS_PER_REGION)
        
        for v in videos:
            parsed_data = parse_video_data(v, region)
            
            # Note: Fetching channel subscriber count for EVERY video can quickly exhaust API quota.
            # In a production system, we should cache channel info or do batch requests.
            # For this MVP ingestion script, we will skip fetching channel data for each video 
            # to save quota, and leave it for the Data Storage or AI Analysis phase if needed.
            
            all_trending_data.append(parsed_data)

    # Save to data directory
    os.makedirs('data', exist_ok=True)
    output_file = f'data/raw_trending_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_trending_data, f, ensure_ascii=False, indent=2)
        
    logger.info(f"Ingestion complete. Saved {len(all_trending_data)} records to {output_file}")

if __name__ == "__main__":
    main()
