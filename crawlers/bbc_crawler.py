"""
BBC News crawler for ADR-related articles
"""
import time
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from datetime import datetime
import sys
import os
import json
import re
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import (
    BBC_SEARCH_URL, SEARCH_KEYWORDS, CRAWL_DELAY,
    MAX_RETRIES, TIMEOUT
)
from database import Database
from content_filter import ContentFilter


class BBCCrawler:
    def __init__(self):
        self.search_url = BBC_SEARCH_URL
        self.db = Database()
        self.filter = ContentFilter()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def search_articles(self, query: str, max_pages: int = 3) -> List[Dict]:
        """
        Search BBC News for articles related to query
        BBC embeds search results in JSON within the HTML
        """
        articles = []
        print(f"  Searching for query: {query}")

        # BBC search doesn't use traditional pagination
        # The initial page contains results
        params = {'q': query}

        for attempt in range(MAX_RETRIES):
            try:
                print(f"  Requesting search results, attempt {attempt + 1}...")
                response = requests.get(
                    self.search_url,
                    params=params,
                    headers=self.headers,
                    timeout=TIMEOUT
                )

                print(f"  Request URL: {response.url}")
                print(f"  Response status: {response.status_code}")

                if response.status_code == 200:
                    # Extract JSON data from window.__INITIAL_DATA__
                    content = response.text

                    # Find the JSON data
                    match = re.search(r'window\.__INITIAL_DATA__\s*=\s*"({.*?})";', content)

                    if match:
                        # The JSON is escaped, need to unescape it
                        json_str = match.group(1)
                        # Unescape the JSON string
                        json_str = json_str.encode().decode('unicode_escape')

                        try:
                            data = json.loads(json_str)

                            # Navigate to search results
                            if 'data' in data:
                                for key, value in data['data'].items():
                                    if 'search-results?' in key:
                                        initial_results = value.get('data', {}).get('initialResults', {})
                                        items = initial_results.get('items', [])

                                        print(f"  Found {len(items)} articles in JSON data")

                                        for item in items:
                                            url = item.get('url', '')
                                            title = item.get('headline', '')
                                            description = item.get('description', '')

                                            if title and url:
                                                article_data = {
                                                    'title': title,
                                                    'url': url,
                                                    'description': description,
                                                    'keywords': query
                                                }
                                                articles.append(article_data)
                                                print(f"  Found article: {title[:50]}")

                                        break
                        except json.JSONDecodeError as e:
                            print(f"  Error parsing JSON: {e}")
                    else:
                        print("  Could not find JSON data in response")

                    break

                else:
                    print(f"BBC search error: {response.status_code}")
                    break

            except Exception as e:
                print(f"Error searching BBC (attempt {attempt + 1}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(CRAWL_DELAY)

        print(f"  Total articles found for '{query}': {len(articles)}")
        return articles

    def fetch_article_content(self, url: str) -> Optional[Dict]:
        """
        Fetch full article content from BBC article URL
        """
        for attempt in range(MAX_RETRIES):
            try:
                response = requests.get(url, headers=self.headers, timeout=TIMEOUT)

                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')

                    # Extract article title
                    title_tag = soup.find('h1')
                    title = title_tag.get_text(strip=True) if title_tag else ''

                    # Extract article content
                    content_parts = []
                    article_body = soup.find_all(['div', 'article'], {'data-component': 'text-block'})

                    if not article_body:
                        # Try alternative selectors
                        article_body = soup.find_all('p', {'class': ['ssrcss-1q0x1qg-Paragraph']})

                    for block in article_body:
                        paragraphs = block.find_all('p')
                        for p in paragraphs:
                            text = p.get_text(strip=True)
                            if text:
                                content_parts.append(text)

                    content = '\n'.join(content_parts)

                    # Extract publish date
                    time_tag = soup.find('time')
                    published_date = time_tag.get('datetime', '') if time_tag else ''

                    # Extract author
                    author_tag = soup.find(['span', 'div'], {'class': ['ssrcss-68pt20-Text-TextContributorName']})
                    author = author_tag.get_text(strip=True) if author_tag else ''

                    return {
                        'title': title,
                        'content': content,
                        'url': url,
                        'author': author,
                        'published_date': published_date,
                        'source': 'BBC'
                    }

                else:
                    print(f"Error fetching article: {response.status_code}")
                    return None

            except Exception as e:
                print(f"Error fetching article content (attempt {attempt + 1}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(CRAWL_DELAY)

        return None

    def crawl(self, keywords: Optional[List[str]] = None, fetch_full_content: bool = True) -> int:
        """
        Crawl BBC News for ADR-related articles
        Returns: number of new articles saved
        """
        if keywords is None:
            keywords = SEARCH_KEYWORDS

        total_saved = 0

        for keyword in keywords:
            print(f"Searching BBC for: {keyword}")
            articles = self.search_articles(keyword)

            # Filter articles for relevance
            print(f"Filtering {len(articles)} articles...")
            filtered_articles = self.filter.filter_articles(articles, verbose=True)
            print(f"Processing {len(filtered_articles)} relevant articles\n")

            for article in filtered_articles:
                if fetch_full_content:
                    print(f"  Fetching full content for: {article['title'][:50]}...")
                    full_article = self.fetch_article_content(article['url'])
                    if full_article:
                        full_article['keywords'] = keyword
                        if self.db.insert_article(full_article):
                            total_saved += 1
                            print(f"  Saved article: {full_article['title'][:50]}...")
                        else:
                            print(f"  Skipped (duplicate): {full_article['title'][:50]}...")
                    else:
                        print(f"  Failed to fetch content for: {article['url']}")
                    time.sleep(CRAWL_DELAY)
                else:
                    article_data = {
                        'title': article['title'],
                        'content': article.get('description', ''),
                        'url': article['url'],
                        'keywords': keyword,
                        'source': 'BBC'
                    }
                    if self.db.insert_article(article_data):
                        total_saved += 1
                        print(f"  Saved article: {article['title'][:50]}...")

            time.sleep(CRAWL_DELAY)

        print(f"BBC crawl complete. Saved {total_saved} new articles.")
        return total_saved


if __name__ == "__main__":
    crawler = BBCCrawler()
    crawler.crawl()
