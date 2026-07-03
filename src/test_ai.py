import logging
from src.ai_analyzer import AIAnalyzer

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test():
    try:
        analyzer = AIAnalyzer()
    except ValueError as e:
        logger.error(e)
        return

    # Mock video data
    mock_video = {
        "title": "I Built a Secret Room in My House!",
        "views": 15000000,
        "likes": 500000,
        "channel_title": "MrBeast Clone",
        "tags": ["secret room", "hide and seek", "building", "challenge"],
        "description": "I hired builders to create a secret room behind a bookshelf and hid from my friends for 24 hours. If they find me, they get $10,000!"
    }

    logger.info("Sending mock video data to Gemini API...")
    result = analyzer.analyze_video(mock_video)
    
    logger.info("Received Response from AI:")
    print(result)

if __name__ == "__main__":
    test()
