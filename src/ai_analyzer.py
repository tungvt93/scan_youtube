import os
import json
import logging
from openai import OpenAI
from .config import DEEPSEEK_API_KEY

logger = logging.getLogger(__name__)

class AIAnalyzer:
    def __init__(self):
        if not DEEPSEEK_API_KEY:
            raise ValueError("DEEPSEEK_API_KEY is not set in .env file.")
        
        # DeepSeek is OpenAI compatible
        self.client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com"
        )
        self.model_name = "deepseek-chat"

    def analyze_video(self, video_data):
        """
        Analyzes video metadata and returns a standardized JSON structure.
        video_data: dict containing title, description, tags, views, likes, etc.
        """
        prompt = f"""
        Bạn là một chuyên gia phân tích nội dung YouTube và xu hướng mạng xã hội.
        Dưới đây là thông tin (metadata) của một video YouTube đang thịnh hành:
        
        - Tiêu đề (Title): {video_data.get('title')}
        - Lượt xem (Views): {video_data.get('views')}
        - Lượt thích (Likes): {video_data.get('likes')}
        - Kênh (Channel): {video_data.get('channel_title')}
        - Thẻ (Tags): {video_data.get('tags')}
        - Mô tả (Description): {video_data.get('description')}
        
        Nhiệm vụ của bạn:
        1. Tính toán điểm số thịnh hành (score từ 0-100) dựa trên mức độ hấp dẫn của tiêu đề, sự liên quan của tags, và tỷ lệ view/like.
        2. Viết 1-2 câu nhận xét (summary) giải thích lý do tại sao video này có tiềm năng hoặc đang trending.
        3. Trích xuất chính xác 5 đến 10 từ khóa cốt lõi (keywords) phản ánh chủ đề chính của video. Các từ khóa này sẽ được dùng để tìm kiếm các video tương tự sau này.

        Bạn BẮT BUỘC phải trả về kết quả dưới dạng một object JSON theo ĐÚNG cấu trúc sau (không kèm theo văn bản markdown nào khác, chỉ output đúng JSON):
        {{
            "score": 85,
            "summary": "Nhận xét của bạn",
            "keywords": ["từ khóa 1", "từ khóa 2"]
        }}
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant designed to output pure JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            return json.loads(result_text)
        except Exception as e:
            logger.error(f"Failed to analyze video with DeepSeek: {e}")
            return {
                "score": 0,
                "summary": "Lỗi phân tích AI",
                "keywords": []
            }
