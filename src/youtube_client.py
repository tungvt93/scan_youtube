import logging
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from .config import YOUTUBE_API_KEY

logger = logging.getLogger(__name__)

class YouTubeClient:
    def __init__(self):
        if not YOUTUBE_API_KEY:
            raise ValueError("YOUTUBE_API_KEY is not set. Please check your .env file.")
        
        self.youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)

    def get_trending_videos(self, region_code="US", max_results=50, category_id=None):
        """
        Fetches the most popular videos for a given region and category.
        """
        try:
            request = self.youtube.videos().list(
                part="snippet,statistics",
                chart="mostPopular",
                regionCode=region_code,
                maxResults=max_results,
                videoCategoryId=category_id
            )
            response = request.execute()
            return response.get('items', [])
        except HttpError as e:
            logger.error(f"An HTTP error occurred for region {region_code}: {e}")
            return []
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}")
            return []

    def get_channel_info(self, channel_id):
        """
        Fetches channel information (including subscriber count).
        """
        try:
            request = self.youtube.channels().list(
                part="snippet,statistics",
                id=channel_id
            )
            response = request.execute()
            items = response.get('items', [])
            if items:
                return items[0]
            return None
        except HttpError as e:
            logger.error(f"An HTTP error occurred for channel {channel_id}: {e}")
            return None

    def search_videos_by_keywords(self, query, published_after, published_before, max_results=50):
        """
        Searches for videos based on a query string and date range.
        published_after and published_before must be RFC 3339 formatted date-time strings.
        """
        try:
            request = self.youtube.search().list(
                part="id,snippet",
                q=query,
                type="video",
                publishedAfter=published_after,
                publishedBefore=published_before,
                maxResults=max_results,
                order="viewCount"
            )
            response = request.execute()
            return response.get('items', [])
        except HttpError as e:
            logger.error(f"An HTTP error occurred during search for query '{query}': {e}")
            return []
        except Exception as e:
            logger.error(f"An unexpected error occurred during search: {e}")
            return []

    def get_videos_statistics(self, video_ids):
        """
        Fetches full statistics for a list of video IDs (max 50 at a time).
        """
        if not video_ids:
            return []
            
        try:
            # YouTube API supports maximum 50 IDs per request
            ids_string = ",".join(video_ids[:50])
            request = self.youtube.videos().list(
                part="snippet,statistics",
                id=ids_string
            )
            response = request.execute()
            return response.get('items', [])
        except HttpError as e:
            logger.error(f"An HTTP error occurred: {e}")
            return []
            
    def get_channels_statistics(self, channel_ids):
        """
        Fetches statistics for a list of channel IDs (max 50 per call).
        Returns a dict mapping channel_id to subscriber_count.
        """
        if not channel_ids:
            return {}
            
        # Ensure unique and chunk into 50s if necessary, but we assume it's <= 50 for now
        channel_ids = list(set(channel_ids))[:50]
        id_str = ",".join(channel_ids)
        
        try:
            request = self.youtube.channels().list(
                part="statistics,contentDetails",
                id=id_str
            )
            response = request.execute()
            
            stats = {}
            for item in response.get('items', []):
                subs = int(item['statistics'].get('subscriberCount', 0))
                uploads_pl = item.get('contentDetails', {}).get('relatedPlaylists', {}).get('uploads', '')
                stats[item['id']] = {
                    "subscriber_count": subs,
                    "uploads_playlist": uploads_pl
                }
            return stats
            
        except HttpError as e:
            logger.error(f"An HTTP error occurred when fetching channel stats: {e}")
            return {}
        except Exception as e:
            logger.error(f"An unexpected error occurred fetching channel stats: {e}")
            return {}

    def get_recent_upload_dates(self, playlist_id, limit=10):
        """
        Fetches the publishedAt dates of the most recent videos in a playlist.
        Returns a list of ISO formatted date strings.
        """
        if not playlist_id:
            return []
            
        try:
            request = self.youtube.playlistItems().list(
                part="snippet",
                playlistId=playlist_id,
                maxResults=limit
            )
            response = request.execute()
            dates = []
            for item in response.get('items', []):
                dates.append(item['snippet']['publishedAt'])
            return dates
        except HttpError as e:
            logger.error(f"An HTTP error occurred fetching playlist items: {e}")
            return []
        except Exception as e:
            logger.error(f"An unexpected error occurred fetching playlist items: {e}")
            return []
