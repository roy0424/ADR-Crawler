"""
Configuration file for ADR crawler
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'adr_data.db')

# Crawler settings
CRAWL_DELAY = 2  # seconds between requests
MAX_RETRIES = 3
TIMEOUT = 30

# Search keywords for ADR (Autonomous Delivery Robot)
SEARCH_KEYWORDS = [
    # "autonomous delivery robot",
    # "ADR delivery",
    # "robot delivery service",
    # "delivery robot",
    # "Starship robot",
    # "Nuro delivery",
    # "sidewalk robot",
    "drone delivery",
    "delivery drone",
    "UAV delivery"
]

# Search keywords for Human Delivery Issues
HUMAN_DELIVERY_KEYWORDS = [
    "delivery driver problems",
    "gig worker delivery",
    "doordash driver issues",
    "uber eats driver",
    "delivery driver shortage",
    "delivery driver safety",
    "delivery driver pay",
    "delivery worker exploitation",
    "food delivery driver",
    "courier problems",
    "delivery job issues",
    "food delivery delay",
    "late food delivery",
    "delivery time problem",
    "slow delivery"
]

# Chinese keywords for Weibo search
WEIBO_KEYWORDS = [
    "配送机器人",      # delivery robot
    "无人配送",        # unmanned delivery
    "自动配送",        # automatic delivery
    "末端配送机器人",  # last-mile delivery robot
    "美团机器人",      # Meituan robot
    "京东机器人",      # JD robot
    "阿里机器人",      # Alibaba robot
    "顺丰机器人",      # SF Express robot
]

# Chinese company accounts to follow on Weibo
WEIBO_COMPANIES = [
    "美团",            # Meituan
    "京东",            # JD.com
    "阿里巴巴",        # Alibaba
    "顺丰速运",        # SF Express
    "菜鸟网络",        # Cainiao Network
]

# Twitter/X API credentials (need to be filled)
TWITTER_API_KEY = os.getenv('TWITTER_API_KEY', '')
TWITTER_API_SECRET = os.getenv('TWITTER_API_SECRET', '')
TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN', '')

# Twitter/X Login credentials (for Selenium)
TWITTER_USERNAME = os.getenv('TWITTER_USERNAME', '')
TWITTER_PASSWORD = os.getenv('TWITTER_PASSWORD', '')
TWITTER_PHONE = os.getenv('TWITTER_PHONE', '01091790424')

# Reddit API credentials (need to be filled)
REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID', '')
REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET', '')
REDDIT_USER_AGENT = os.getenv('REDDIT_USER_AGENT', 'ADR-Crawler/1.0')

# BBC News settings
BBC_BASE_URL = "https://www.bbc.com"
BBC_SEARCH_URL = "https://www.bbc.co.uk/search"  # .co.uk provides JSON data, .com uses different structure

# Content filtering settings
# Keywords that should be present in relevant content (at least one)
RELEVANCE_KEYWORDS = [
    "delivery", "deliveries", "delivered",
    "robot", "robots", "robotic", "autonomous",
    "starship", "nuro", "serve robotics",
    "last mile", "last-mile",
    "sidewalk", "pavement",
    "package", "parcel", "grocery", "food delivery"
]

# Keywords that indicate irrelevant content (exclude if present)
EXCLUSION_KEYWORDS = [
    "military", "weapon", "weapons", "killer robot",
    "warfare", "combat", "missile", "drone attack",
    "sex robot", "humanoid robot", "industrial robot",
    "vacuum robot", "roomba", "lawn mower",
    "surgery", "surgical robot", "medical robot",
    "space robot", "underwater robot", "mars rover"
]
