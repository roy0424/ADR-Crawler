"""
Reddit crawler for ADR-related posts
"""
import time
import requests
from typing import List, Dict, Optional
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import (
    REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT,
    SEARCH_KEYWORDS, CRAWL_DELAY, MAX_RETRIES, TIMEOUT
)
from database import Database
from content_filter import ContentFilter


class RedditCrawler:
    def __init__(self):
        self.client_id = REDDIT_CLIENT_ID
        self.client_secret = REDDIT_CLIENT_SECRET
        self.user_agent = REDDIT_USER_AGENT
        self.db = Database()
        self.filter = ContentFilter()
        self.access_token = None
        self.headers = {'User-Agent': self.user_agent}

        if self.client_id and self.client_secret:
            self._authenticate()

    def _authenticate(self):
        """
        Authenticate with Reddit API to get access token
        """
        auth = requests.auth.HTTPBasicAuth(self.client_id, self.client_secret)
        data = {
            'grant_type': 'client_credentials'
        }
        headers = {'User-Agent': self.user_agent}

        try:
            response = requests.post(
                'https://www.reddit.com/api/v1/access_token',
                auth=auth,
                data=data,
                headers=headers,
                timeout=TIMEOUT
            )

            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data.get('access_token')
                self.headers['Authorization'] = f"Bearer {self.access_token}"
                print("Reddit authentication successful")
            else:
                print(f"Reddit authentication failed: {response.status_code}")

        except Exception as e:
            print(f"Error authenticating with Reddit: {e}")

    def search_posts(self, query: str, subreddit: str = 'all', limit: int = 100) -> List[Dict]:
        """
        Search Reddit posts using Reddit API
        """
        if not self.access_token:
            print("Warning: Reddit API credentials not configured, using public API with limitations")
            return self._search_public_api(query, subreddit, limit)

        posts = []
        url = f"https://oauth.reddit.com/r/{subreddit}/search"

        params = {
            'q': query,
            'limit': min(limit, 100),
            'sort': 'relevance',
            'restrict_sr': subreddit != 'all',
            't': 'all'
        }

        for attempt in range(MAX_RETRIES):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=TIMEOUT
                )

                if response.status_code == 200:
                    data = response.json()

                    if 'data' in data and 'children' in data['data']:
                        for post in data['data']['children']:
                            post_data = post['data']

                            reddit_post = {
                                'post_id': post_data['id'],
                                'subreddit': post_data['subreddit'],
                                'title': post_data['title'],
                                'content': post_data.get('selftext', ''),
                                'url': f"https://reddit.com{post_data['permalink']}",
                                'author': post_data.get('author', '[deleted]'),
                                'score': post_data.get('score', 0),
                                'num_comments': post_data.get('num_comments', 0),
                                'posted_date': datetime.fromtimestamp(
                                    post_data['created_utc']
                                ).isoformat(),
                                'keywords': query
                            }
                            posts.append(reddit_post)

                    break

                elif response.status_code == 429:
                    print("Rate limit hit, waiting...")
                    time.sleep(60)
                else:
                    print(f"Reddit API error: {response.status_code}")
                    break

            except Exception as e:
                print(f"Error fetching Reddit posts (attempt {attempt + 1}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(CRAWL_DELAY)

        return posts

    def _search_public_api(self, query: str, subreddit: str = 'all', limit: int = 100) -> List[Dict]:
        """
        Search using public Reddit JSON API (no authentication required but limited)
        """
        posts = []
        url = f"https://www.reddit.com/r/{subreddit}/search.json"

        params = {
            'q': query,
            'limit': min(limit, 100),
            'sort': 'relevance',
            'restrict_sr': subreddit != 'all',
            't': 'all'
        }

        for attempt in range(MAX_RETRIES):
            try:
                response = requests.get(
                    url,
                    headers={'User-Agent': self.user_agent},
                    params=params,
                    timeout=TIMEOUT
                )

                if response.status_code == 200:
                    data = response.json()

                    if 'data' in data and 'children' in data['data']:
                        for post in data['data']['children']:
                            post_data = post['data']

                            reddit_post = {
                                'post_id': post_data['id'],
                                'subreddit': post_data['subreddit'],
                                'title': post_data['title'],
                                'content': post_data.get('selftext', ''),
                                'url': f"https://reddit.com{post_data['permalink']}",
                                'author': post_data.get('author', '[deleted]'),
                                'score': post_data.get('score', 0),
                                'num_comments': post_data.get('num_comments', 0),
                                'posted_date': datetime.fromtimestamp(
                                    post_data['created_utc']
                                ).isoformat(),
                                'keywords': query
                            }
                            posts.append(reddit_post)

                    break

                elif response.status_code == 429:
                    print("Rate limit hit, waiting...")
                    time.sleep(60)
                else:
                    print(f"Reddit API error: {response.status_code}")
                    break

            except Exception as e:
                print(f"Error fetching Reddit posts (attempt {attempt + 1}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(CRAWL_DELAY)

        return posts

    def get_post_comments(self, post_id: str, permalink: str, limit: int = 100) -> List[Dict]:
        """
        Get comments for a specific Reddit post
        """
        comments = []

        if self.access_token:
            url = f"https://oauth.reddit.com{permalink}"
        else:
            url = f"https://www.reddit.com{permalink}.json"

        for attempt in range(MAX_RETRIES):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    params={'limit': limit} if not self.access_token else {},
                    timeout=TIMEOUT
                )

                if response.status_code == 200:
                    data = response.json()

                    # Reddit returns [post_data, comments_data]
                    if isinstance(data, list) and len(data) > 1:
                        comments_listing = data[1]

                        if 'data' in comments_listing and 'children' in comments_listing['data']:
                            comments = self._extract_comments(
                                comments_listing['data']['children'],
                                post_id
                            )

                    break

                elif response.status_code == 429:
                    print("Rate limit hit, waiting...")
                    time.sleep(60)
                else:
                    print(f"Reddit API error: {response.status_code}")
                    break

            except Exception as e:
                print(f"Error fetching comments (attempt {attempt + 1}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(CRAWL_DELAY)

        return comments

    def _extract_comments(self, comment_children: List, post_id: str, parent_id: str = None) -> List[Dict]:
        """
        Recursively extract comments from Reddit API response
        """
        comments = []

        for child in comment_children:
            if child['kind'] == 't1':  # t1 = comment
                comment_data = child['data']

                # Skip "more comments" objects
                if comment_data.get('body') in [None, '[deleted]', '[removed]']:
                    continue

                comment = {
                    'comment_id': comment_data['id'],
                    'post_id': post_id,
                    'parent_id': parent_id or post_id,
                    'author': comment_data.get('author', '[deleted]'),
                    'content': comment_data.get('body', ''),
                    'score': comment_data.get('score', 0),
                    'posted_date': datetime.fromtimestamp(
                        comment_data['created_utc']
                    ).isoformat()
                }
                comments.append(comment)

                # Recursively get replies
                if 'replies' in comment_data and comment_data['replies']:
                    if isinstance(comment_data['replies'], dict):
                        replies_data = comment_data['replies']
                        if 'data' in replies_data and 'children' in replies_data['data']:
                            replies = self._extract_comments(
                                replies_data['data']['children'],
                                post_id,
                                comment_data['id']
                            )
                            comments.extend(replies)

        return comments

    def crawl(self, keywords: Optional[List[str]] = None, subreddits: Optional[List[str]] = None,
              start_date: Optional[str] = None, end_date: Optional[str] = None, data_category: str = 'robot_delivery') -> int:
        """
        Crawl Reddit for posts (saves ALL data without filtering)

        Args:
            data_category: Category for the data ('robot_delivery' or 'human_delivery_issues')

        Returns: number of new posts saved
        """
        if keywords is None:
            keywords = SEARCH_KEYWORDS

        if subreddits is None:
            # Select subreddits based on data category
            if data_category == 'human_delivery_issues':
                # Subreddits for human delivery worker issues
                subreddits = [
                    'all',
                    'doordash',
                    'UberEATS',
                    'couriersofreddit',
                    'deliverydrivers',
                    'grubhubdrivers',
                    'InstacartShoppers',
                    'amazondspdrivers',
                    'antiwork',
                    'WorkReform'
                ]
            else:
                # Subreddits for robot/autonomous delivery
                subreddits = ['all', 'technology', 'Futurology', 'robotics', 'SelfDrivingCars']

        total_saved = 0
        total_comments_saved = 0

        # Parse dates if provided
        start_timestamp = None
        end_timestamp = None
        if start_date:
            start_timestamp = datetime.fromisoformat(start_date.replace('Z', '+00:00')).timestamp()
        if end_date:
            end_timestamp = datetime.fromisoformat(end_date.replace('Z', '+00:00')).timestamp()

        for subreddit in subreddits:
            for keyword in keywords:
                print(f"Searching Reddit r/{subreddit} for: {keyword}")
                posts = self.search_posts(keyword, subreddit)

                # Save ALL posts without filtering
                print(f"Saving {len(posts)} posts (no filtering)...")

                for post in posts:
                    # Filter by date if specified
                    if start_timestamp or end_timestamp:
                        post_timestamp = datetime.fromisoformat(post['posted_date']).timestamp()
                        if start_timestamp and post_timestamp < start_timestamp:
                            continue
                        if end_timestamp and post_timestamp > end_timestamp:
                            continue

                    # Set data_category for post
                    post['data_category'] = data_category

                    if self.db.insert_reddit_post(post):
                        total_saved += 1
                        print(f"  💾 Saved post: {post['title'][:50]}...")

                        # Get and save comments for this post
                        print(f"    📩 Fetching comments for post {post['post_id']}...")
                        comments = self.get_post_comments(
                            post['post_id'],
                            post['url'].replace('https://reddit.com', '')
                        )

                        comment_count = 0
                        for comment in comments:
                            # Set data_category for comment
                            comment['data_category'] = data_category

                            if self.db.insert_reddit_comment(comment):
                                comment_count += 1
                                total_comments_saved += 1

                        print(f"    ✅ Saved {comment_count} comments")
                        time.sleep(CRAWL_DELAY)  # Rate limiting between comment requests

                time.sleep(CRAWL_DELAY)

        print(f"Reddit crawl complete. Saved {total_saved} new posts and {total_comments_saved} comments.")
        return total_saved


if __name__ == "__main__":
    crawler = RedditCrawler()
    crawler.crawl()
