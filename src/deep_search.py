import os
import json
import logging
from datetime import datetime, timedelta, timezone
from src.youtube_client import YouTubeClient

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configurable filters
MIN_VIEWS = 100000
DAYS_AGO_START = 21 # 3 weeks ago
DAYS_AGO_END = 1    # 1 day ago

def run_deep_search(keywords):
    """
    Executes a deep search on YouTube using the provided keywords.
    Filters:
      - Upload time: between DAYS_AGO_START and DAYS_AGO_END days ago
      - Views: >= MIN_VIEWS
    """
    try:
        client = YouTubeClient()
    except ValueError as e:
        logger.error(f"Failed to initialize YouTube Client: {e}")
        return []

    # Calculate RFC 3339 formatted dates
    now = datetime.now(timezone.utc)
    published_after = (now - timedelta(days=DAYS_AGO_START)).isoformat()
    published_before = (now - timedelta(days=DAYS_AGO_END)).isoformat()
    
    # We replace +00:00 with Z for YouTube API format requirement
    published_after = published_after.replace("+00:00", "Z")
    published_before = published_before.replace("+00:00", "Z")

    logger.info(f"Time range: {published_after} to {published_before}")

    all_found_videos = []

    for keyword in keywords:
        logger.info(f"Searching for keyword: '{keyword}'")
        search_results = client.search_videos_by_keywords(
            query=keyword,
            published_after=published_after,
            published_before=published_before,
            max_results=50 # We can paginate in the future if needed
        )
        
        # Extract video IDs from search results
        video_ids = [item['id']['videoId'] for item in search_results if item['id'].get('videoId')]
        
        if not video_ids:
            logger.info(f"No videos found for keyword '{keyword}' in the given time range.")
            continue

        # Get full statistics for these videos
        stats_results = client.get_videos_statistics(video_ids)
        
        for video in stats_results:
            snippet = video.get('snippet', {})
            statistics = video.get('statistics', {})
            views = int(statistics.get('viewCount', 0))
            
            if views >= MIN_VIEWS:
                # Video meets the criteria
                parsed_data = {
                    "video_id": video.get("id"),
                    "search_keyword": keyword,
                    "title": snippet.get("title"),
                    "published_at": snippet.get("publishedAt"),
                    "channel_id": snippet.get("channelId"),
                    "channel_title": snippet.get("channelTitle"),
                    "views": views,
                    "likes": int(statistics.get("likeCount", 0)),
                    "comments": int(statistics.get("commentCount", 0))
                }
                all_found_videos.append(parsed_data)

    # De-duplicate by video_id since multiple keywords might yield the same video
    unique_videos = {v['video_id']: v for v in all_found_videos}.values()
    final_list = list(unique_videos)

    logger.info(f"Deep search complete. Found {len(final_list)} unique videos matching criteria.")
    
    # Save to data directory
    os.makedirs('data', exist_ok=True)
    output_file = f'data/deep_search_{datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")}.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(final_list, f, ensure_ascii=False, indent=2)
        
    logger.info(f"Saved results to {output_file}")
    return final_list

if __name__ == "__main__":
    # Mock keywords that would normally come from the AIAnalyzer
    sample_keywords = ["gameplay", "tutorial", "vlog", "review"]
    run_deep_search(sample_keywords)
