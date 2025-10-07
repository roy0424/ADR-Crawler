"""
Weibo crawler for Chinese delivery robot news
Uses direct API calls with cookies (simpler than WeiboSpider library)
"""
import time
import json
import requests
from typing import List, Dict, Optional
from datetime import datetime
import sys
import os
from urllib.parse import quote
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import WEIBO_KEYWORDS, CRAWL_DELAY
from database import Database
from content_filter import ContentFilter


class WeiboCrawler:
    def __init__(self):
        self.db = Database()
        self.filter = ContentFilter()
        self.cookie_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'weibospider_data', 'cookie.txt')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Referer': 'https://s.weibo.com/',
        })

    def load_cookies(self) -> bool:
        """Load cookies from cookie.txt file"""
        if not os.path.exists(self.cookie_file):
            return False

        try:
            cookies_dict = {}
            with open(self.cookie_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    if '=' in line:
                        name, value = line.split('=', 1)
                        cookies_dict[name.strip()] = value.strip()

            if not cookies_dict:
                return False

            # Add cookies to session
            for name, value in cookies_dict.items():
                self.session.cookies.set(name, value, domain='.weibo.com')

            print(f"✅ Loaded {len(cookies_dict)} cookies")
            return True

        except Exception as e:
            print(f"❌ Error loading cookies: {e}")
            return False

    def search_keyword(self, keyword: str, max_results: int = 20) -> List[Dict]:
        """
        Search Weibo for keyword using search API

        Args:
            keyword: Chinese keyword to search
            max_results: Maximum number of posts to retrieve

        Returns:
            List of post dictionaries
        """
        posts = []

        try:
            print(f"  → Searching Weibo for: {keyword}")

            # Weibo search API URL
            # This uses the web search API endpoint
            encoded_keyword = quote(keyword)
            url = f"https://s.weibo.com/weibo?q={encoded_keyword}"

            response = self.session.get(url, timeout=30)

            if response.status_code != 200:
                print(f"  ⚠️  Failed to search (status {response.status_code})")
                return []

            # Check if we got redirected to login
            if 'login' in response.url or 'passport' in response.url:
                print(f"  ⚠️  Login required - cookies may be invalid")
                return []

            # Try to extract JSON data from the page
            # Weibo embeds data in script tags
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')

            # Look for script tags with data
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string and 'v2' in str(script.string) and 'mblog' in str(script.string):
                    # This might contain post data
                    # Extract and parse JSON
                    try:
                        # Simple extraction - may need adjustment
                        import re
                        json_match = re.search(r'\$render_data\s*=\s*(\[.*?\])\[0\]', script.string)
                        if json_match:
                            json_str = json_match.group(1)
                            # Decode escaped JSON
                            data = json.loads(json_str)[0]
                            if 'status' in data:
                                # Process posts
                                print(f"  ✓ Found data structure")
                                # TODO: Parse actual posts from data structure
                    except:
                        pass

            print(f"  ℹ️  Direct API search is complex - alternative: use WeiboSpider manually")
            print(f"  ℹ️  For now, returning empty results")

        except Exception as e:
            print(f"  ❌ Error searching Weibo: {e}")

        return posts

    def crawl(self, keywords: Optional[List[str]] = None, max_results_per_keyword: int = 20) -> int:
        """
        Crawl Weibo for delivery robot posts

        NOTE: Direct Weibo API crawling is complex due to anti-scraping measures.
        Recommended approach:
        1. Use WeiboSpider library (scrapy-based)
        2. Or manually collect data and import

        Args:
            keywords: List of Chinese keywords to search
            max_results_per_keyword: Maximum posts to collect per keyword

        Returns:
            number of new posts saved
        """
        if keywords is None:
            keywords = WEIBO_KEYWORDS

        print("\n" + "="*60)
        print("WEIBO CRAWLER - SETUP INSTRUCTIONS")
        print("="*60)
        print("")
        print("Due to Weibo's anti-scraping measures, we recommend:")
        print("")
        print("Option 1: Use WeiboSpider (Recommended)")
        print("  1. cd /tmp/WeiboSpider")
        print("  2. Edit weibospider/cookie.txt with your cookies")
        print("  3. Edit weibospider/spiders/search.py to set keywords")
        print("  4. Run: python run_spider.py search")
        print("  5. Import results from output/*.jsonl")
        print("")
        print("Option 2: Manual Collection")
        print("  1. Login to https://s.weibo.com")
        print(f"  2. Search for keywords: {', '.join(keywords[:3])}")
        print("  3. Save posts manually")
        print("")
        print("="*60)

        # Try to load cookies anyway
        if self.load_cookies():
            print("\n✅ Cookies loaded - attempting search...")
            total_saved = 0

            for keyword in keywords[:1]:  # Test with first keyword only
                posts = self.search_keyword(keyword, max_results=max_results_per_keyword)

                if posts:
                    for post in posts:
                        is_relevant, _ = self.filter.is_relevant(post)
                        if is_relevant and self.db.insert_weibo_post(post):
                            total_saved += 1

            return total_saved
        else:
            print("\n⚠️  No cookies found")
            print(f"Add cookies to: {self.cookie_file}")

        return 0


if __name__ == "__main__":
    crawler = WeiboCrawler()
    crawler.crawl()
