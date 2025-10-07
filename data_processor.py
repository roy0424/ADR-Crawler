"""
Data preprocessing and filtering for delivery robot analysis
Filters out irrelevant content and prepares data for sentiment analysis
"""
import re
from typing import Dict, List, Optional
from database import Database


class DataProcessor:
    """Process and filter crawled data for delivery robot analysis"""

    # Keywords related to delivery robots (English)
    DELIVERY_ROBOT_KEYWORDS = [
        'delivery robot', 'autonomous delivery', 'robot delivery',
        'doordash dot', 'serve robotics', 'starship', 'kiwibot',
        'autonomous robot', 'delivery bot', 'robot courier',
        'sidewalk robot', 'food robot', 'package robot',
        'self-driving delivery', 'robotic delivery',
        'delivery drone', 'service robot', 'nuro', 'sidewalk delivery',
        'last-mile robot', 'last mile robot', 'robotaxi', 'autonomous vehicle'
    ]

    # Keywords related to delivery robots (Chinese)
    DELIVERY_ROBOT_KEYWORDS_CHINESE = [
        '配送机器人', '外卖机器人', '送餐机器人', '无人配送',
        '自主配送', '机器人配送', '智能配送', '配送小车',
        '送货机器人', '快递机器人', '无人车配送', '自动配送',
        '机器人外卖', '送外卖机器人', '配送车'
    ]

    # Keywords that indicate irrelevant content (English)
    IRRELEVANT_KEYWORDS = [
        'marriage', 'divorce', 'wedding', 'laundry', 'husband', 'wife',
        'pregnant', 'girlfriend', 'boyfriend', 'relationship',
        'tesla car delivery', 'car deliveries', 'vehicle delivery',  # Tesla car shipping
        'tesla fsd', 'cybertruck', 'model 3', 'model y'  # Tesla cars
    ]

    # Keywords that indicate irrelevant content (Chinese)
    IRRELEVANT_KEYWORDS_CHINESE = [
        '结婚', '离婚', '婚礼', '老公', '老婆', '怀孕', '男朋友', '女朋友',
        '特斯拉', '汽车交付', '电动车', '新能源车'
    ]

    # Minimum content length to be considered valid (reduced from 10 to 5)
    MIN_CONTENT_LENGTH = 5
    MAX_CONTENT_LENGTH = 5000  # Filter out extremely long posts (likely spam/irrelevant)

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()

    def is_relevant(self, content: str, title: str = "") -> bool:
        """
        Check if content is relevant to delivery robots

        Args:
            content: The text content to check
            title: Optional title (for Reddit posts)

        Returns:
            bool: True if content is relevant
        """
        if not content or len(content) < self.MIN_CONTENT_LENGTH:
            return False

        if len(content) > self.MAX_CONTENT_LENGTH:
            return False

        # Combine content and title for checking
        text = (content + " " + title).lower()

        # Check for irrelevant keywords first
        for keyword in self.IRRELEVANT_KEYWORDS:
            if keyword in text:
                return False

        # Check for delivery robot keywords
        for keyword in self.DELIVERY_ROBOT_KEYWORDS:
            if keyword in text:
                return True

        return False

    def is_relevant_chinese(self, content: str) -> bool:
        """
        Check if Chinese content is relevant to delivery robots

        Args:
            content: The Chinese text content to check

        Returns:
            bool: True if content is relevant
        """
        if not content or len(content) < self.MIN_CONTENT_LENGTH:
            return False

        if len(content) > self.MAX_CONTENT_LENGTH:
            return False

        # Check for irrelevant keywords first
        for keyword in self.IRRELEVANT_KEYWORDS_CHINESE:
            if keyword in content:
                return False

        # Check for delivery robot keywords
        for keyword in self.DELIVERY_ROBOT_KEYWORDS_CHINESE:
            if keyword in content:
                return True

        return False

    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text for analysis (English)

        Args:
            text: Raw text to clean

        Returns:
            str: Cleaned text
        """
        if not text:
            return ""

        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)

        # Remove mentions (@username)
        text = re.sub(r'@\w+', '', text)

        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?-]', '', text)

        return text.strip()

    def clean_chinese_text(self, text: str) -> str:
        """
        Clean and normalize Chinese text for analysis

        Args:
            text: Raw Chinese text to clean

        Returns:
            str: Cleaned text
        """
        if not text:
            return ""

        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)

        # Remove mentions (@username in Chinese)
        text = re.sub(r'@[\u4e00-\u9fa5a-zA-Z0-9_-]+', '', text)

        # Remove hashtags but keep content
        text = re.sub(r'#([^#]+)#', r'\1', text)

        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove emojis and special characters (but keep Chinese punctuation)
        text = re.sub(r'[^\u4e00-\u9fa5\u3000-\u303f\uff00-\uffefa-zA-Z0-9\s。！？，、；：""''（）【】《》…—·]', '', text)

        return text.strip()

    def get_filtered_twitter_posts(self, start_date: Optional[str] = None,
                                   end_date: Optional[str] = None) -> List[Dict]:
        """Get filtered and relevant Twitter posts"""
        posts = self.db.get_all_twitter_posts(start_date, end_date)
        filtered_posts = []

        for post in posts:
            content = post.get('content', '')
            if self.is_relevant(content):
                post['cleaned_content'] = self.clean_text(content)
                filtered_posts.append(post)

        return filtered_posts

    def get_filtered_twitter_replies(self, tweet_id: Optional[str] = None) -> List[Dict]:
        """
        Get Twitter replies for filtered posts
        NOTE: Does NOT filter reply content - if the parent tweet is relevant,
        all replies are included regardless of content
        """
        # First, get all filtered tweets
        filtered_tweets = self.get_filtered_twitter_posts()
        filtered_tweet_ids = {t.get('tweet_id') for t in filtered_tweets}

        if tweet_id:
            # Get replies for specific tweet (only if tweet is filtered)
            if tweet_id not in filtered_tweet_ids:
                return []
            replies = self.db.get_twitter_replies(tweet_id)
        else:
            # Get all replies for ALL filtered tweets
            conn = self.db.get_connection()
            conn.row_factory = lambda cursor, row: {
                col[0]: row[idx] for idx, col in enumerate(cursor.description)
            }
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM twitter_replies')
            all_replies = cursor.fetchall()
            conn.close()

            # Filter to only include replies to filtered tweets
            replies = [r for r in all_replies if r.get('tweet_id') in filtered_tweet_ids]

        # Clean content but don't filter by relevance
        filtered_replies = []
        for reply in replies:
            content = reply.get('content', '')
            if content and len(content.strip()) >= 3:  # Only basic length check
                reply['cleaned_content'] = self.clean_text(content)
                filtered_replies.append(reply)

        return filtered_replies

    def get_filtered_reddit_posts(self, start_date: Optional[str] = None,
                                  end_date: Optional[str] = None) -> List[Dict]:
        """Get filtered and relevant Reddit posts"""
        posts = self.db.get_all_reddit_posts(start_date, end_date)
        filtered_posts = []

        for post in posts:
            content = post.get('content', '')
            title = post.get('title', '')
            if self.is_relevant(content, title):
                post['cleaned_content'] = self.clean_text(content)
                post['cleaned_title'] = self.clean_text(title)
                filtered_posts.append(post)

        return filtered_posts

    def get_filtered_reddit_comments(self, post_id: Optional[str] = None) -> List[Dict]:
        """
        Get Reddit comments for filtered posts
        NOTE: Does NOT filter comment content - if the parent post is relevant,
        all comments are included regardless of content
        """
        # First, get all filtered posts
        filtered_posts = self.get_filtered_reddit_posts()
        filtered_post_ids = {p.get('post_id') for p in filtered_posts}

        if post_id:
            # Get comments for specific post (only if post is filtered)
            if post_id not in filtered_post_ids:
                return []
            comments = self.db.get_reddit_comments(post_id)
        else:
            # Get all comments for ALL filtered posts
            conn = self.db.get_connection()
            conn.row_factory = lambda cursor, row: {
                col[0]: row[idx] for idx, col in enumerate(cursor.description)
            }
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM reddit_comments')
            all_comments = cursor.fetchall()
            conn.close()

            # Filter to only include comments on filtered posts
            comments = [c for c in all_comments if c.get('post_id') in filtered_post_ids]

        # Clean content but don't filter by relevance
        filtered_comments = []
        for comment in comments:
            content = comment.get('content', '')
            if content and len(content.strip()) >= 3:  # Only basic length check
                comment['cleaned_content'] = self.clean_text(content)
                filtered_comments.append(comment)

        return filtered_comments

    def get_by_category_twitter_posts(self, data_category: str) -> List[Dict]:
        """Get Twitter posts by data_category (preprocessed filtered data, English only)"""
        conn = self.db.get_connection()
        conn.row_factory = lambda cursor, row: {
            col[0]: row[idx] for idx, col in enumerate(cursor.description)
        }
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM twitter_posts WHERE data_category = ? AND language = ?', (data_category, 'EN'))
        posts = cursor.fetchall()
        conn.close()

        # Clean content
        for post in posts:
            post['cleaned_content'] = self.clean_text(post.get('content', ''))

        return posts

    def get_by_category_twitter_replies(self, data_category: str) -> List[Dict]:
        """Get Twitter replies by data_category (preprocessed filtered data, English only)"""
        conn = self.db.get_connection()
        conn.row_factory = lambda cursor, row: {
            col[0]: row[idx] for idx, col in enumerate(cursor.description)
        }
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM twitter_replies WHERE data_category = ? AND language = ?', (data_category, 'EN'))
        replies = cursor.fetchall()
        conn.close()

        # Clean content
        for reply in replies:
            reply['cleaned_content'] = self.clean_text(reply.get('content', ''))

        return replies

    def get_by_category_reddit_posts(self, data_category: str) -> List[Dict]:
        """Get Reddit posts by data_category (preprocessed filtered data, English only)"""
        conn = self.db.get_connection()
        conn.row_factory = lambda cursor, row: {
            col[0]: row[idx] for idx, col in enumerate(cursor.description)
        }
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM reddit_posts WHERE data_category = ? AND language = ?', (data_category, 'EN'))
        posts = cursor.fetchall()
        conn.close()

        # Clean content
        for post in posts:
            post['cleaned_content'] = self.clean_text(post.get('content', ''))
            post['cleaned_title'] = self.clean_text(post.get('title', ''))

        return posts

    def get_by_category_reddit_comments(self, data_category: str) -> List[Dict]:
        """Get Reddit comments by data_category (preprocessed filtered data, English only)"""
        conn = self.db.get_connection()
        conn.row_factory = lambda cursor, row: {
            col[0]: row[idx] for idx, col in enumerate(cursor.description)
        }
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM reddit_comments WHERE data_category = ? AND language = ?', (data_category, 'EN'))
        comments = cursor.fetchall()
        conn.close()

        # Clean content
        for comment in comments:
            comment['cleaned_content'] = self.clean_text(comment.get('content', ''))

        return comments

    def get_filtered_weibo_posts(self, start_date: Optional[str] = None,
                                  end_date: Optional[str] = None,
                                  data_category: str = 'china_delivery') -> List[Dict]:
        """
        Get filtered and relevant Weibo posts (Chinese content)

        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter
            data_category: Category filter (default: 'china_delivery')

        Returns:
            list: Filtered Weibo posts
        """
        posts = self.db.get_all_weibo_posts(start_date, end_date)
        filtered_posts = []

        for post in posts:
            # Filter by category
            if post.get('data_category') != data_category:
                continue

            content = post.get('content', '')
            if self.is_relevant_chinese(content):
                post['cleaned_content'] = self.clean_chinese_text(content)
                filtered_posts.append(post)

        return filtered_posts

    def get_by_category_weibo_posts(self, data_category: str = 'china_delivery') -> List[Dict]:
        """
        Get Weibo posts by data_category (preprocessed filtered data, Chinese only)

        Args:
            data_category: Category filter (default: 'china_delivery')

        Returns:
            list: Weibo posts with cleaned content
        """
        conn = self.db.get_connection()
        conn.row_factory = lambda cursor, row: {
            col[0]: row[idx] for idx, col in enumerate(cursor.description)
        }
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM weibo_posts WHERE data_category = ?', (data_category,))
        posts = cursor.fetchall()
        conn.close()

        # Clean content
        for post in posts:
            post['cleaned_content'] = self.clean_chinese_text(post.get('content', ''))

        return posts

    def get_stats(self) -> Dict:
        """Get statistics on filtered vs total data"""
        twitter_posts = self.db.get_all_twitter_posts()
        twitter_replies_conn = self.db.get_connection()
        cursor = twitter_replies_conn.cursor()
        cursor.execute('SELECT * FROM twitter_replies')
        twitter_replies = cursor.fetchall()
        twitter_replies_conn.close()

        reddit_posts = self.db.get_all_reddit_posts()
        reddit_comments_conn = self.db.get_connection()
        cursor = reddit_comments_conn.cursor()
        cursor.execute('SELECT * FROM reddit_comments')
        reddit_comments = cursor.fetchall()
        reddit_comments_conn.close()

        weibo_posts = self.db.get_all_weibo_posts()

        filtered_twitter_posts = self.get_filtered_twitter_posts()
        filtered_twitter_replies = self.get_filtered_twitter_replies()
        filtered_reddit_posts = self.get_filtered_reddit_posts()
        filtered_reddit_comments = self.get_filtered_reddit_comments()
        filtered_weibo_posts = self.get_filtered_weibo_posts()

        return {
            'twitter_posts': {
                'total': len(twitter_posts),
                'filtered': len(filtered_twitter_posts),
                'percentage': len(filtered_twitter_posts) / len(twitter_posts) * 100 if twitter_posts else 0
            },
            'twitter_replies': {
                'total': len(twitter_replies),
                'filtered': len(filtered_twitter_replies),
                'percentage': len(filtered_twitter_replies) / len(twitter_replies) * 100 if twitter_replies else 0
            },
            'reddit_posts': {
                'total': len(reddit_posts),
                'filtered': len(filtered_reddit_posts),
                'percentage': len(filtered_reddit_posts) / len(reddit_posts) * 100 if reddit_posts else 0
            },
            'reddit_comments': {
                'total': len(reddit_comments),
                'filtered': len(filtered_reddit_comments),
                'percentage': len(filtered_reddit_comments) / len(reddit_comments) * 100 if reddit_comments else 0
            },
            'weibo_posts': {
                'total': len(weibo_posts),
                'filtered': len(filtered_weibo_posts),
                'percentage': len(filtered_weibo_posts) / len(weibo_posts) * 100 if weibo_posts else 0
            }
        }


if __name__ == '__main__':
    processor = DataProcessor()
    stats = processor.get_stats()

    print("=" * 60)
    print("Data Filtering Statistics")
    print("=" * 60)

    for platform, data in stats.items():
        print(f"\n{platform.upper().replace('_', ' ')}:")
        print(f"  Total: {data['total']}")
        print(f"  Filtered (relevant): {data['filtered']}")
        print(f"  Percentage: {data['percentage']:.2f}%")

    print("\n" + "=" * 60)
    print("\nNote: Weibo posts use Chinese keywords for filtering")
    print("English platforms (Twitter, Reddit, BBC) use English keywords")
    print("=" * 60)
