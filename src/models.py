from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from src.database import Base
from datetime import datetime

class Channel(Base):
    __tablename__ = "channels"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    subscriber_count = Column(Integer, default=0)
    avg_upload_interval_hours = Column(Float, nullable=True)

    videos = relationship("Video", back_populates="channel")

class Video(Base):
    __tablename__ = "videos"

    id = Column(String, primary_key=True, index=True)
    channel_id = Column(String, ForeignKey("channels.id"), nullable=False)
    title = Column(String, nullable=False)
    published_at = Column(DateTime, nullable=True)
    region = Column(String, nullable=True)
    
    # Metrics
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    
    # Search metadata
    search_keyword = Column(String, nullable=True)
    
    # AI Data
    ai_score = Column(Integer, nullable=True)
    ai_summary = Column(String, nullable=True)
    ai_keywords = Column(JSON, nullable=True) # Stores list of keywords
    
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    channel = relationship("Channel", back_populates="videos")
