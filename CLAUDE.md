# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ADR Crawler is a web scraping system for collecting social media data about Autonomous Delivery Robots (ADR). It crawls Twitter/X, Reddit, BBC News, and Weibo for delivery robot-related content and stores it in a SQLite database for sentiment analysis.

## Architecture

### Core Components

**Database Layer** (`database.py`)
- Single `Database` class managing all data operations
- SQLite with WAL (Write-Ahead Logging) for concurrency
- Six main tables: `articles`, `twitter_posts`, `twitter_replies`, `reddit_posts`, `reddit_comments`, `weibo_posts`
- All insert methods return `bool` (True on success, False on duplicate/error)
- Uses `INSERT OR IGNORE` for Weibo, `try/except IntegrityError` for others
- Location: Root directory

**Crawler Architecture** (`crawlers/`)
- Each crawler is independent: `TwitterCrawler`, `RedditCrawler`, `BBCCrawler`, `WeiboCrawler`
- Twitter uses Selenium with undetected-chromedriver (requires login)
- Reddit and BBC use requests + BeautifulSoup (no authentication)
- Weibo uses weibo-search package integration
- All crawlers integrate with `Database` for storage and `ContentFilter` for relevance checking
- Location: `crawlers/` directory

**Data Processing** (`data_processor.py`)
- `DataProcessor` class filters and cleans collected data
- Two-stage filtering: excludes irrelevant keywords first, then checks for delivery robot keywords
- Provides `get_filtered_*` methods for each data type
- `clean_text()` removes URLs, mentions, and normalizes whitespace
- Location: Root directory

**Content Filtering** (`content_filter.py`)
- `ContentFilter` class determines if content is ADR-relevant
- Checks for delivery robot keywords and excludes irrelevant topics
- Used during crawling to avoid storing spam/off-topic content
- Location: Root directory

**Configuration** (`config.py`)
- Centralized settings for all crawlers
- Keywords in English (Twitter, BBC, Reddit) and Chinese (Weibo)
- API credentials loaded from `.env` via python-dotenv
- `SEARCH_KEYWORDS`: English delivery robot terms
- `WEIBO_KEYWORDS`: Chinese delivery robot terms (配送机器人, 无人配送, etc.)
- Database path now points to `data/adr_data.db`
- Location: Root directory

**Analysis Layer** (`analyzers/`)
- `sentiment_analyzer.py`: English sentiment analysis using VADER
- `sentiment_analyzer_chinese.py`: Chinese sentiment analysis using SnowNLP
- `keyword_extractor.py`: Extracts important keywords from text
- `concern_feature_analyzer.py`: Identifies concerns and features mentioned
- `transition_analyzer.py`: Analyzes sentiment transitions over time
- Location: `analyzers/` directory

**Utility Scripts** (`scripts/`)
- Export tools (`scripts/export/`): Excel, JSON export functionality
- Weibo tools (`scripts/weibo/`): Weibo-specific analysis and processing
- General utilities (`scripts/utils/`): Data viewing, statistics, preprocessing
- Location: `scripts/` directory with subdirectories

### Application Interfaces

**CLI** (`main.py`)
- Primary interface via argparse
- `python main.py --source [twitter|bbc|reddit|all]`
- `python main.py --stats` shows database statistics
- Uses `ADRCrawler` orchestrator class to run crawlers sequentially
- Location: Root directory

**Web API** (`app.py`)
- Flask REST API for web-based crawling and data access
- Runs crawlers in background threads to avoid blocking
- Endpoints: `/api/stats`, `/api/crawl`, `/api/data/<source>`, `/api/reddit/comments/<post_id>`, `/api/twitter/replies/<tweet_id>`
- Uses Flask-CORS for cross-origin requests
- Location: Root directory

## Commands

### Setup and Dependencies

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Environment Configuration

Copy `.env` file and configure credentials:
- `TWITTER_USERNAME`, `TWITTER_PASSWORD`, `TWITTER_PHONE` - Twitter/X login
- `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` - Reddit API credentials
- No BBC credentials needed (web scraping)

### Running Crawlers

```bash
# Crawl all sources
python main.py

# Crawl specific source
python main.py --source twitter
python main.py --source reddit
python main.py --source bbc

# View statistics
python main.py --stats

# Run data processor (filtering stats)
python data_processor.py
```

### Web Interface

```bash
# Start Flask app
python app.py
# Access at http://localhost:5000
```

### Data Analysis

```bash
# Sentiment analysis
python analyzers/sentiment_analyzer.py              # English
python analyzers/sentiment_analyzer_chinese.py      # Chinese

# Keyword extraction
python analyzers/keyword_extractor.py

# Export data
python scripts/export/export_to_excel.py
python scripts/export/export_sentiment_to_excel.py
python scripts/export/generate_report.py
```

### Database

```bash
# View database stats
python scripts/utils/view_data.py

# View category stats
python scripts/utils/view_category_stats.py

# Direct SQLite access
sqlite3 data/adr_data.db
```

## Key Implementation Details

### Twitter Crawler Specifics
- Uses Selenium with anti-detection measures (`undetected-chromedriver`)
- Requires manual login flow (username → password → optional phone verification)
- Scrolls search results to load dynamic content
- Extracts tweet metadata: likes, retweets, replies counts
- Can fetch replies for each tweet using nested reply threads

### Reddit Crawler Specifics
- Uses PRAW-like approach or direct requests to Reddit API
- Requires OAuth2 authentication (client credentials flow)
- Respects rate limits (60 requests/minute)
- Crawls both posts and comments for each post
- Searches across multiple subreddits related to robotics, technology, delivery

### Date Filtering
- All data stores `posted_date` (original post date) and `crawled_date` (collection timestamp)
- Database methods accept optional `start_date` and `end_date` for filtering
- Dates stored as ISO format strings

### Duplicate Prevention
- Twitter: `tweet_id` UNIQUE constraint
- Reddit: `post_id` UNIQUE constraint
- BBC: `url` UNIQUE constraint
- Weibo: `weibo_id` UNIQUE constraint
- Database insert methods silently fail on duplicates (return False)

### Data Filtering Strategy
The filtering happens in two places:
1. **During crawling** (`ContentFilter` in crawlers) - Prevents storing irrelevant data
2. **Post-processing** (`DataProcessor`) - Further refines data for analysis

## Database Schema Notes

- All tables use INTEGER PRIMARY KEY AUTOINCREMENT
- Foreign keys: `twitter_replies.tweet_id` → `twitter_posts.tweet_id`, `reddit_comments.post_id` → `reddit_posts.post_id`
- `keywords` field stores the search term that found each item (for tracking which queries work best)
- WAL mode enables concurrent reads during writes

## Project Structure Changes

The project has been reorganized for better maintainability:

```
Old Location → New Location
───────────────────────────────────────────────────────
sentiment_analyzer*.py → analyzers/
keyword_extractor.py → analyzers/
transition_analyzer.py → analyzers/

export_*.py → scripts/export/
generate_report.py → scripts/export/

analyze_weibo.py → scripts/weibo/
*weibo*.py → scripts/weibo/

view_data.py → scripts/utils/
preprocess_data.py → scripts/utils/

adr_data.db → data/
*.xlsx → data/
```

## Important Notes

### Crawler Specifics
- Twitter crawler is most fragile (requires login, subject to bot detection)
- BBC crawler must respect robots.txt and rate limits
- Reddit has strict rate limiting (60 req/min)
- Weibo uses weibo-search package integration

### Database
- Database uses WAL mode - never commit inside long loops
- Database location changed to `data/adr_data.db`
- All import statements in code should reference the new `data/` location

### Configuration
- All crawlers should use `CRAWL_DELAY` from config between requests
- Database path in `config.py` should be `data/adr_data.db`
- Environment variables loaded from `.env` via python-dotenv

### Code Organization
- Core modules (database.py, config.py, content_filter.py, data_processor.py) remain in root
- Analysis modules moved to `analyzers/`
- Utility scripts organized in `scripts/` subdirectories
- Data files (DB, Excel) stored in `data/`
