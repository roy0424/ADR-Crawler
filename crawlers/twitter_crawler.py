"""
Twitter/X crawler for ADR-related posts using Selenium
Redesigned from scratch with stable login and crawling
"""
import time
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import sys
import os
import re
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import SEARCH_KEYWORDS, CRAWL_DELAY, TWITTER_USERNAME, TWITTER_PASSWORD, TWITTER_PHONE
from database import Database
from content_filter import ContentFilter

# Import selenium
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.keys import Keys
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    print("Warning: Selenium not installed. Run: pip install selenium")
    SELENIUM_AVAILABLE = False


class TwitterCrawler:
    def __init__(self):
        self.db = Database()
        self.filter = ContentFilter()
        self.driver = None
        self.logged_in = False

    def _split_date_range_by_weeks(self, start_date: str, end_date: str, weeks: int = 2) -> List[tuple]:
        """
        Split date range into intervals of specified weeks

        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            weeks: Number of weeks per interval (default: 2)

        Returns:
            List of (start, end) date tuples in 'YYYY-MM-DD' format
        """
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')

        intervals = []
        current = start
        delta = timedelta(weeks=weeks)

        while current < end:
            next_date = min(current + delta, end)
            intervals.append((
                current.strftime('%Y-%m-%d'),
                next_date.strftime('%Y-%m-%d')
            ))
            current = next_date

        return intervals

    def init_driver(self, headless=False):
        """Initialize Chrome driver with Selenium"""
        if not SELENIUM_AVAILABLE:
            print("  Selenium not available")
            return False

        try:
            options = webdriver.ChromeOptions()

            if headless:
                options.add_argument('--headless')

            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--window-size=1920,1080')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

            # Exclude automation flags
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)

            self.driver = webdriver.Chrome(options=options)

            # Hide webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            print("  ✅ Browser initialized")
            return True

        except Exception as e:
            print(f"  ❌ Error initializing browser: {e}")
            return False

    def close_driver(self):
        """Close the browser"""
        if self.driver:
            try:
                self.driver.quit()
                print("  Browser closed")
            except:
                pass
            self.driver = None
            self.logged_in = False

    def login(self):
        """Login to Twitter/X"""
        if not self.driver:
            print("  Driver not initialized")
            return False

        if self.logged_in:
            print("  Already logged in")
            return True

        if not TWITTER_USERNAME or not TWITTER_PASSWORD:
            print("  Twitter credentials not configured in .env file")
            return False

        try:
            print("  Logging in to Twitter/X...")
            self.driver.get("https://x.com/i/flow/login")
            time.sleep(5)

            # Enter username
            print("  → Entering username...")
            username_input = WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[autocomplete="username"]'))
            )
            username_input.clear()
            for char in TWITTER_USERNAME:
                username_input.send_keys(char)
                time.sleep(0.05)
            time.sleep(1)

            # Press Enter or click Next
            username_input.send_keys(Keys.ENTER)
            time.sleep(5)

            # Check if phone verification is required
            try:
                print("  → Checking for phone verification...")
                phone_input = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'input[data-testid="ocfEnterTextTextInput"]'))
                )
                print("  → Phone verification required, entering phone number...")
                phone_input.clear()
                for char in TWITTER_PHONE:
                    phone_input.send_keys(char)
                    time.sleep(0.05)
                time.sleep(1)
                phone_input.send_keys(Keys.ENTER)
                time.sleep(5)
                print("  → Phone number submitted")
            except TimeoutException:
                print("  → No phone verification needed")
                pass

            # Enter password
            print("  → Entering password...")
            password_input = WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[name="password"]'))
            )
            password_input.clear()
            for char in TWITTER_PASSWORD:
                password_input.send_keys(char)
                time.sleep(0.05)
            time.sleep(1)

            # Press Enter to login
            password_input.send_keys(Keys.ENTER)
            time.sleep(10)

            # Check if login was successful by looking for navigation elements
            current_url = self.driver.current_url
            print(f"  → Current URL: {current_url}")

            try:
                # Look for the navigation sidebar which appears after login
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'nav[role="navigation"]'))
                )
                print("  ✅ Login successful! (Found navigation)")
                self.logged_in = True
                return True
            except:
                # Alternative check: look for "Home" link
                try:
                    self.driver.find_element(By.XPATH, '//a[@aria-label="Home" or @href="/home"]')
                    print("  ✅ Login successful! (Found Home link)")
                    self.logged_in = True
                    return True
                except:
                    print(f"  ⚠️  Login failed - couldn't find navigation elements")
                    # Save screenshot for debugging
                    try:
                        screenshot_path = '/Users/kyhan/adr-crawler/login_failed.png'
                        self.driver.save_screenshot(screenshot_path)
                        print(f"  Screenshot saved: {screenshot_path}")
                    except:
                        pass
                    return False

        except Exception as e:
            print(f"  ❌ Login failed: {e}")
            return False

    def search_tweets(self, query: str, max_results: int = 30, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """
        Search tweets using Selenium with optional date range

        Args:
            query: Search query string
            max_results: Maximum number of tweets to collect
            start_date: Start date in format 'YYYY-MM-DD' (e.g., '2024-01-01')
            end_date: End date in format 'YYYY-MM-DD' (e.g., '2024-12-31')
        """
        if not self.driver:
            return []

        # Ensure we're logged in
        if not self.logged_in:
            if not self.login():
                print("  Cannot search - login required")
                return []

        tweets = []

        try:
            # Build advanced search query with date filters
            search_query = query

            # Add date filters to query if provided
            if start_date:
                search_query += f" since:{start_date}"
            if end_date:
                search_query += f" until:{end_date}"

            # URL encode the query
            encoded_query = search_query.replace(' ', '%20')
            search_url = f"https://x.com/search?q={encoded_query}&src=typed_query&f=live"

            date_info = ""
            if start_date or end_date:
                date_info = f" (from: {start_date or 'beginning'} to: {end_date or 'now'})"
            print(f"  Searching: {query}{date_info}")

            self.driver.get(search_url)
            time.sleep(5)

            # Check for rate limit
            try:
                rate_limit_text = self.driver.find_element(By.XPATH, "//*[contains(text(), 'rate limit') or contains(text(), 'Rate limit')]")
                if rate_limit_text:
                    print(f"  ⚠️  Rate limit detected! Waiting 1 minute...")
                    time.sleep(60)  # Wait 1 minute
                    self.driver.get(search_url)
                    time.sleep(5)
            except:
                pass  # No rate limit message found, continue normally

            # Scroll and collect tweets
            scroll_attempts = 0
            max_scrolls = 10
            no_new_tweets_count = 0

            while scroll_attempts < max_scrolls and len(tweets) < max_results:
                prev_count = len(tweets)

                # Find tweet articles
                tweet_elements = self.driver.find_elements(By.CSS_SELECTOR, 'article[data-testid="tweet"]')
                print(f"  → Found {len(tweet_elements)} tweet elements on page, collected {len(tweets)} unique so far")

                for element in tweet_elements:
                    if len(tweets) >= max_results:
                        break

                    try:
                        tweet_data = self._parse_tweet_element(element, query)
                        if tweet_data and not any(t['tweet_id'] == tweet_data['tweet_id'] for t in tweets):
                            tweets.append(tweet_data)
                    except Exception as e:
                        continue

                # If we have enough tweets, stop
                if len(tweets) >= max_results:
                    break

                # Check if we got new tweets
                if len(tweets) == prev_count:
                    no_new_tweets_count += 1
                    print(f"  → No new tweets found ({no_new_tweets_count}/3)")
                    if no_new_tweets_count >= 3:
                        print(f"  → Stopping: No new tweets after 3 consecutive scrolls")
                        break
                else:
                    no_new_tweets_count = 0

                # Scroll down smoothly
                print(f"  → Scrolling down (attempt {scroll_attempts + 1}/{max_scrolls})...")
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

                # Wait for content to load
                time.sleep(4)

                scroll_attempts += 1

            print(f"  ✅ Collected {len(tweets)} tweets")

        except Exception as e:
            print(f"  ❌ Error searching tweets: {e}")

        return tweets

    def _parse_tweet_element(self, element, query: str) -> Optional[Dict]:
        """Parse individual tweet element"""
        try:
            # Get tweet link and ID
            tweet_link = element.find_element(By.CSS_SELECTOR, 'a[href*="/status/"]')
            tweet_url = tweet_link.get_attribute('href')

            match = re.search(r'/status/(\d+)', tweet_url)
            if not match:
                return None
            tweet_id = match.group(1)

            # Get username
            try:
                username_elem = element.find_element(By.CSS_SELECTOR, 'div[data-testid="User-Name"] a[href^="/"]')
                username = username_elem.get_attribute('href').strip('/').split('/')[-1]
            except:
                username = 'unknown'

            # Get tweet content
            try:
                content_elem = element.find_element(By.CSS_SELECTOR, 'div[data-testid="tweetText"]')
                content = content_elem.text
            except:
                content = ''

            if not content:
                return None

            # Get engagement metrics
            likes = self._extract_metric(element, 'like')
            retweets = self._extract_metric(element, 'retweet')
            replies = self._extract_metric(element, 'reply')

            # Get timestamp
            try:
                time_elem = element.find_element(By.CSS_SELECTOR, 'time')
                posted_date = time_elem.get_attribute('datetime')
            except:
                posted_date = datetime.now().isoformat()

            return {
                'tweet_id': tweet_id,
                'content': content,
                'username': username,
                'user_id': username,
                'url': tweet_url,
                'likes': likes,
                'retweets': retweets,
                'replies': replies,
                'posted_date': posted_date,
                'keywords': query
            }

        except Exception as e:
            return None

    def _extract_metric(self, element, metric_type: str) -> int:
        """Extract engagement metric from tweet element"""
        try:
            button = element.find_element(By.CSS_SELECTOR, f'button[data-testid="{metric_type}"]')
            aria_label = button.get_attribute('aria-label') or ''

            # Extract number from aria-label
            match = re.search(r'(\d+(?:\.\d+)?)\s*([KMB]?)', aria_label)
            if match:
                num = float(match.group(1))
                suffix = match.group(2).upper()

                multipliers = {'K': 1000, 'M': 1000000, 'B': 1000000000}
                return int(num * multipliers.get(suffix, 1))
        except:
            pass
        return 0

    def get_tweet_replies(self, tweet_url: str, max_replies: int = None) -> List[Dict]:
        """Get replies for a specific tweet. If max_replies is None, collect all available replies."""
        if not self.driver or not self.logged_in:
            return []

        replies = []
        unlimited_mode = max_replies is None

        try:
            print(f"    → Fetching replies from: {tweet_url}")
            self.driver.get(tweet_url)
            time.sleep(3)  # Initial load wait time

            # Check for rate limit
            try:
                rate_limit_text = self.driver.find_element(By.XPATH, "//*[contains(text(), 'rate limit') or contains(text(), 'Rate limit')]")
                if rate_limit_text:
                    print(f"    ⚠️  Rate limit detected! Waiting 1 minute...")
                    time.sleep(60)  # Wait 1 minute
                    self.driver.get(tweet_url)
                    time.sleep(3)
            except:
                pass  # No rate limit message found, continue normally

            # Scroll to load more replies
            scroll_attempts = 0
            max_scrolls = 20 if unlimited_mode else 5
            no_new_replies_count = 0

            while scroll_attempts < max_scrolls:
                prev_count = len(replies)

                # Find reply articles (excluding the main tweet)
                reply_elements = self.driver.find_elements(By.CSS_SELECTOR, 'article[data-testid="tweet"]')
                print(f"    → Found {len(reply_elements)} elements, {len(replies)} unique replies so far")

                # Skip first element (main tweet)
                for element in reply_elements[1:]:
                    # If max_replies is set, check limit
                    if not unlimited_mode and len(replies) >= max_replies:
                        break

                    try:
                        reply_data = self._parse_reply_element(element)
                        if reply_data and not any(r['reply_id'] == reply_data['reply_id'] for r in replies):
                            replies.append(reply_data)
                    except:
                        continue

                # If max_replies is set and reached, stop
                if not unlimited_mode and len(replies) >= max_replies:
                    break

                # Check if we got new replies
                if len(replies) == prev_count:
                    no_new_replies_count += 1
                    print(f"    → No new replies found ({no_new_replies_count}/2)")
                    if no_new_replies_count >= 2:
                        print(f"    → Stopping: No new replies after 2 consecutive scrolls")
                        break
                else:
                    no_new_replies_count = 0

                # Scroll down
                print(f"    → Scrolling for more replies (attempt {scroll_attempts + 1}/{max_scrolls})...")
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

                # Wait for content to load
                time.sleep(3)

                scroll_attempts += 1

            mode_text = "all available" if unlimited_mode else f"up to {max_replies}"
            print(f"    → Collected {len(replies)} replies ({mode_text}, scrolled {scroll_attempts} times)")

        except Exception as e:
            print(f"    ⚠️  Error fetching replies: {e}")

        return replies

    def _parse_reply_element(self, element) -> Optional[Dict]:
        """Parse a reply element"""
        try:
            # Get reply link and ID
            reply_link = element.find_element(By.CSS_SELECTOR, 'a[href*="/status/"]')
            reply_url = reply_link.get_attribute('href')

            match = re.search(r'/status/(\d+)', reply_url)
            if not match:
                return None
            reply_id = match.group(1)

            # Get username
            try:
                username_elem = element.find_element(By.CSS_SELECTOR, 'div[data-testid="User-Name"] a[href^="/"]')
                username = username_elem.get_attribute('href').strip('/').split('/')[-1]
            except:
                username = 'unknown'

            # Get reply content
            try:
                content_elem = element.find_element(By.CSS_SELECTOR, 'div[data-testid="tweetText"]')
                content = content_elem.text
            except:
                content = ''

            if not content:
                return None

            # Get metrics
            likes = self._extract_metric(element, 'like')
            retweets = self._extract_metric(element, 'retweet')

            # Get timestamp
            try:
                time_elem = element.find_element(By.CSS_SELECTOR, 'time')
                posted_date = time_elem.get_attribute('datetime')
            except:
                posted_date = datetime.now().isoformat()

            return {
                'reply_id': reply_id,
                'username': username,
                'content': content,
                'likes': likes,
                'retweets': retweets,
                'posted_date': posted_date
            }

        except Exception as e:
            return None

    def crawl(self, keywords: Optional[List[str]] = None, start_date: Optional[str] = None, end_date: Optional[str] = None, data_category: str = 'robot_delivery') -> int:
        """
        Crawl Twitter for posts (saves ALL data without filtering)

        Args:
            keywords: List of keywords to search
            start_date: Start date in format 'YYYY-MM-DD' (e.g., '2024-01-01')
            end_date: End date in format 'YYYY-MM-DD' (e.g., '2024-12-31')
            data_category: Category for the data ('robot_delivery' or 'human_delivery_issues')

        Returns:
            number of new posts saved
        """
        if keywords is None:
            keywords = SEARCH_KEYWORDS

        total_saved = 0

        try:
            # Initialize browser (non-headless for stability)
            if not self.init_driver(headless=False):
                print("❌ Failed to initialize browser")
                return 0

            # Login once
            if not self.login():
                print("❌ Failed to login")
                return 0

            # Split date range into 1-month intervals if provided
            date_intervals = []
            if start_date and end_date:
                date_intervals = self._split_date_range_by_weeks(start_date, end_date, weeks=4)
                print(f"\n📅 Date range: {start_date} → {end_date}")
                print(f"   Split into {len(date_intervals)} intervals of 1 month each")
            else:
                # No date filtering, single search
                date_intervals = [(start_date, end_date)]

            # Search for each keyword
            for keyword in keywords:
                print(f"\n🔍 Searching Twitter for: '{keyword}'")

                # Search each date interval
                for interval_idx, (interval_start, interval_end) in enumerate(date_intervals, 1):
                    if len(date_intervals) > 1:
                        print(f"\n  📆 Interval {interval_idx}/{len(date_intervals)}: {interval_start} → {interval_end}")

                    tweets = self.search_tweets(keyword, max_results=30, start_date=interval_start, end_date=interval_end)

                    # Save ALL tweets without filtering
                    print(f"  Saving {len(tweets)} tweets (no filtering)...")

                    for tweet in tweets:
                        # Set data_category for tweet
                        tweet['data_category'] = data_category

                        is_new_tweet = self.db.insert_twitter_post(tweet)

                        if is_new_tweet:
                            total_saved += 1
                            print(f"    💾 Saved: @{tweet['username']}: {tweet['content'][:60]}...")
                        else:
                            print(f"    ⏭️  Skipped (duplicate): @{tweet['username']}: {tweet['content'][:60]}...")

                        # Get replies for tweets with any replies (even if tweet is duplicate)
                        if tweet.get('replies', 0) > 0:
                            reply_count = tweet['replies']
                            print(f"      📩 Fetching all available replies ({reply_count} total)...")

                            # Collect all available replies (no limit)
                            replies = self.get_tweet_replies(tweet['url'], max_replies=None)

                            # Save replies
                            replies_saved = 0
                            replies_skipped = 0
                            for reply in replies:
                                reply['tweet_id'] = tweet['tweet_id']
                                reply['parent_id'] = tweet['tweet_id']
                                reply['data_category'] = data_category  # Set data_category for reply

                                if self.db.insert_twitter_reply(reply):
                                    replies_saved += 1
                                else:
                                    replies_skipped += 1

                            print(f"      ✅ Saved {replies_saved} replies, skipped {replies_skipped} duplicates")

                    time.sleep(CRAWL_DELAY)

            print(f"\n✅ Twitter crawl complete. Saved {total_saved} new tweets.")

        except Exception as e:
            print(f"\n❌ Crawl error: {e}")

        finally:
            # Always close browser
            self.close_driver()

        return total_saved


if __name__ == "__main__":
    crawler = TwitterCrawler()
    crawler.crawl()
