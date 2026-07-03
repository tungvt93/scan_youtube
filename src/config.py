import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# YouTube API Key
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# DeepSeek API Key
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# Database URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///youtube_data.db")

# List of regions to scan (ISO 3166-1 alpha-2)
# Americas: US, MX, BR, AR, CA
# Europe: DE, FR, GB, IT, ES
# Asia: JP, KR
REGION_CODES = [
    "US", "MX", "BR", "AR", "CA",
    "DE", "FR", "GB", "IT", "ES",
    "JP", "KR"
]

# Max results per region/category combination (to save quota)
MAX_RESULTS_PER_REGION = 10

# YouTube Video Category IDs to track
CATEGORY_IDS = {
    "Sports": "17",
    "Gaming": "20",
    "People & Blogs": "22",
    "Comedy": "23",
    "Entertainment": "24",
    "News & Politics": "25",
    "Howto & Style": "26",
    "Science & Technology": "28"
}
