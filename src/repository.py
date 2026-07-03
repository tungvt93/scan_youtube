from sqlalchemy.orm import Session
from src.models import Channel, Video
from datetime import datetime

class Repository:
    def __init__(self, db: Session):
        self.db = db

    def upsert_channel(self, channel_data):
        channel = self.db.query(Channel).filter(Channel.id == channel_data['id']).first()
        if channel:
            channel.title = channel_data['title']
            channel.subscriber_count = channel_data['subscriber_count']
            if 'avg_upload_interval_hours' in channel_data:
                channel.avg_upload_interval_hours = channel_data['avg_upload_interval_hours']
        else:
            channel = Channel(
                id=channel_data['id'],
                title=channel_data['title'],
                subscriber_count=channel_data['subscriber_count'],
                avg_upload_interval_hours=channel_data.get('avg_upload_interval_hours')
            )
            self.db.add(channel)
        self.db.commit()
        return channel

    def upsert_video(self, video_data):
        video = self.db.query(Video).filter(Video.id == video_data['id']).first()
        
        # Helper to parse datetime
        published_at = video_data.get('published_at')
        if isinstance(published_at, str):
            try:
                # Handle format like 2024-06-01T10:00:00Z
                published_at = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                # make offset naive for sqlite compatibility
                published_at = published_at.replace(tzinfo=None)
            except Exception:
                published_at = None

        if not video:
            video = Video(
                id=video_data['id'],
                channel_id=video_data['channel_id'],
                title=video_data['title'],
                published_at=published_at,
                views=video_data.get('views', 0),
                likes=video_data.get('likes', 0),
                comments=video_data.get('comments', 0),
                region=video_data.get('region'),
                search_keyword=video_data.get('search_keyword'),
                ai_score=video_data.get('ai_score'),
                ai_summary=video_data.get('ai_summary'),
                ai_keywords=video_data.get('ai_keywords')
            )
            self.db.add(video)
        else:
            video.views = video_data.get('views', video.views)
            video.likes = video_data.get('likes', video.likes)
            video.comments = video_data.get('comments', video.comments)
            
            # Update AI data if provided
            if 'ai_score' in video_data: video.ai_score = video_data['ai_score']
            if 'ai_summary' in video_data: video.ai_summary = video_data['ai_summary']
            if 'ai_keywords' in video_data: video.ai_keywords = video_data['ai_keywords']
            if 'search_keyword' in video_data: video.search_keyword = video_data['search_keyword']
            if 'region' in video_data: video.region = video_data['region']

        self.db.commit()
        return video
