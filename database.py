"""
Database models and operations for ADR crawler
"""
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict
from config import DB_PATH


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.execute('PRAGMA journal_mode=WAL')  # Write-Ahead Logging for better concurrency
        return conn

    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Articles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT,
                url TEXT UNIQUE NOT NULL,
                author TEXT,
                published_date TEXT,
                crawled_date TEXT NOT NULL,
                keywords TEXT,
                metadata TEXT
            )
        ''')

        # Twitter/X posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS twitter_posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tweet_id TEXT UNIQUE NOT NULL,
                username TEXT,
                user_id TEXT,
                content TEXT NOT NULL,
                url TEXT,
                likes INTEGER DEFAULT 0,
                retweets INTEGER DEFAULT 0,
                replies INTEGER DEFAULT 0,
                posted_date TEXT,
                crawled_date TEXT NOT NULL,
                keywords TEXT
            )
        ''')

        # Reddit posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reddit_posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT UNIQUE NOT NULL,
                subreddit TEXT,
                title TEXT NOT NULL,
                content TEXT,
                url TEXT,
                author TEXT,
                score INTEGER DEFAULT 0,
                num_comments INTEGER DEFAULT 0,
                posted_date TEXT,
                crawled_date TEXT NOT NULL,
                keywords TEXT
            )
        ''')

        # Reddit comments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reddit_comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                comment_id TEXT UNIQUE NOT NULL,
                post_id TEXT NOT NULL,
                parent_id TEXT,
                author TEXT,
                content TEXT NOT NULL,
                score INTEGER DEFAULT 0,
                posted_date TEXT,
                crawled_date TEXT NOT NULL,
                FOREIGN KEY (post_id) REFERENCES reddit_posts (post_id)
            )
        ''')

        # Twitter/X replies table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS twitter_replies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reply_id TEXT UNIQUE NOT NULL,
                tweet_id TEXT NOT NULL,
                parent_id TEXT,
                username TEXT,
                content TEXT NOT NULL,
                likes INTEGER DEFAULT 0,
                retweets INTEGER DEFAULT 0,
                posted_date TEXT,
                crawled_date TEXT NOT NULL,
                FOREIGN KEY (tweet_id) REFERENCES twitter_posts (tweet_id)
            )
        ''')

        # Weibo posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weibo_posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                weibo_id TEXT UNIQUE NOT NULL,
                username TEXT,
                user_id TEXT,
                content TEXT NOT NULL,
                url TEXT,
                likes INTEGER DEFAULT 0,
                reposts INTEGER DEFAULT 0,
                comments INTEGER DEFAULT 0,
                posted_date TEXT,
                crawled_date TEXT NOT NULL,
                keywords TEXT,
                source_app TEXT,
                images TEXT,
                data_category TEXT DEFAULT 'robot_delivery',
                translated_content TEXT
            )
        ''')

        # Sentiment analysis results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sentiment_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_type TEXT NOT NULL,
                source_id TEXT NOT NULL,
                content_preview TEXT,
                sentiment TEXT NOT NULL,
                vader_score REAL,
                textblob_score REAL,
                confidence REAL,
                method TEXT,
                analyzed_date TEXT NOT NULL,
                UNIQUE(source_type, source_id)
            )
        ''')

        # Keywords and topics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS keywords_extracted (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_type TEXT NOT NULL,
                source_id TEXT NOT NULL,
                keyword TEXT NOT NULL,
                topic_category TEXT,
                extracted_date TEXT NOT NULL
            )
        ''')

        # Statistics summary table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS statistics_summary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_date TEXT NOT NULL,
                platform TEXT NOT NULL,
                total_posts INTEGER,
                positive_count INTEGER,
                negative_count INTEGER,
                neutral_count INTEGER,
                positive_pct REAL,
                negative_pct REAL,
                neutral_pct REAL,
                avg_vader_score REAL,
                top_keywords TEXT,
                top_topics TEXT,
                created_date TEXT NOT NULL
            )
        ''')

        conn.commit()
        conn.close()

    def insert_article(self, article_data: Dict) -> bool:
        """Insert BBC article into database"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO articles (source, title, content, url, author,
                                     published_date, crawled_date, keywords, metadata, data_category)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                article_data.get('source', 'BBC'),
                article_data['title'],
                article_data.get('content', ''),
                article_data['url'],
                article_data.get('author', ''),
                article_data.get('published_date', ''),
                datetime.now().isoformat(),
                article_data.get('keywords', ''),
                article_data.get('metadata', ''),
                article_data.get('data_category', 'robot_delivery')
            ))

            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error inserting article: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def insert_twitter_post(self, post_data: Dict) -> bool:
        """Insert Twitter/X post into database"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO twitter_posts (tweet_id, username, user_id, content, url,
                                          likes, retweets, replies, posted_date,
                                          crawled_date, keywords, data_category)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                post_data['tweet_id'],
                post_data.get('username', ''),
                post_data.get('user_id', ''),
                post_data['content'],
                post_data.get('url', ''),
                post_data.get('likes', 0),
                post_data.get('retweets', 0),
                post_data.get('replies', 0),
                post_data.get('posted_date', ''),
                datetime.now().isoformat(),
                post_data.get('keywords', ''),
                post_data.get('data_category', 'robot_delivery')
            ))

            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error inserting twitter post: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def insert_reddit_post(self, post_data: Dict) -> bool:
        """Insert Reddit post into database"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO reddit_posts (post_id, subreddit, title, content, url,
                                         author, score, num_comments, posted_date,
                                         crawled_date, keywords, data_category)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                post_data['post_id'],
                post_data.get('subreddit', ''),
                post_data['title'],
                post_data.get('content', ''),
                post_data.get('url', ''),
                post_data.get('author', ''),
                post_data.get('score', 0),
                post_data.get('num_comments', 0),
                post_data.get('posted_date', ''),
                datetime.now().isoformat(),
                post_data.get('keywords', ''),
                post_data.get('data_category', 'robot_delivery')
            ))

            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error inserting reddit post: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def get_all_articles(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """Get all articles from database with optional date filtering"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = 'SELECT * FROM articles WHERE 1=1'
        params = []

        if start_date:
            query += ' AND published_date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND published_date <= ?'
            params.append(end_date)

        query += ' ORDER BY crawled_date DESC'

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_all_twitter_posts(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """Get all Twitter posts from database with optional date filtering"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = 'SELECT * FROM twitter_posts WHERE 1=1'
        params = []

        if start_date:
            query += ' AND posted_date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND posted_date <= ?'
            params.append(end_date)

        query += ' ORDER BY crawled_date DESC'

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_all_reddit_posts(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """Get all Reddit posts from database with optional date filtering"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = 'SELECT * FROM reddit_posts WHERE 1=1'
        params = []

        if start_date:
            query += ' AND posted_date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND posted_date <= ?'
            params.append(end_date)

        query += ' ORDER BY crawled_date DESC'

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def insert_weibo_post(self, post_data: Dict) -> bool:
        """Insert Weibo post into database"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT OR IGNORE INTO weibo_posts
                (weibo_id, username, user_id, content, url, likes, reposts, comments,
                 posted_date, crawled_date, keywords, source_app, images, data_category)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                post_data.get('weibo_id'),
                post_data.get('username'),
                post_data.get('user_id'),
                post_data.get('content'),
                post_data.get('url'),
                post_data.get('likes', 0),
                post_data.get('reposts', 0),
                post_data.get('comments', 0),
                post_data.get('posted_date'),
                datetime.now().isoformat(),
                post_data.get('keywords'),
                post_data.get('source_app'),
                post_data.get('images'),
                post_data.get('data_category', 'robot_delivery')
            ))

            conn.commit()
            return cursor.rowcount > 0

        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error inserting Weibo post: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def get_all_weibo_posts(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """Get all Weibo posts from database with optional date filtering"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = 'SELECT * FROM weibo_posts WHERE 1=1'
        params = []

        if start_date:
            query += ' AND posted_date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND posted_date <= ?'
            params.append(end_date)

        query += ' ORDER BY crawled_date DESC'

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def insert_reddit_comment(self, comment_data: Dict) -> bool:
        """Insert Reddit comment into database"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO reddit_comments (comment_id, post_id, parent_id, author,
                                            content, score, posted_date, crawled_date, data_category)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                comment_data['comment_id'],
                comment_data['post_id'],
                comment_data.get('parent_id', ''),
                comment_data.get('author', ''),
                comment_data['content'],
                comment_data.get('score', 0),
                comment_data.get('posted_date', ''),
                datetime.now().isoformat(),
                comment_data.get('data_category', 'robot_delivery')
            ))

            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error inserting reddit comment: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def get_reddit_comments(self, post_id: str) -> List[Dict]:
        """Get all comments for a specific Reddit post"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM reddit_comments
            WHERE post_id = ?
            ORDER BY posted_date ASC
        ''', (post_id,))

        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def insert_twitter_reply(self, reply_data: Dict) -> bool:
        """Insert Twitter reply into database"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO twitter_replies (reply_id, tweet_id, parent_id, username,
                                            content, likes, retweets, posted_date, crawled_date, data_category)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                reply_data['reply_id'],
                reply_data['tweet_id'],
                reply_data.get('parent_id', ''),
                reply_data.get('username', ''),
                reply_data['content'],
                reply_data.get('likes', 0),
                reply_data.get('retweets', 0),
                reply_data.get('posted_date', ''),
                datetime.now().isoformat(),
                reply_data.get('data_category', 'robot_delivery')
            ))

            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error inserting twitter reply: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def get_twitter_replies(self, tweet_id: str) -> List[Dict]:
        """Get all replies for a specific tweet"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM twitter_replies
            WHERE tweet_id = ?
            ORDER BY posted_date ASC
        ''', (tweet_id,))

        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_data_by_category(self, category: str) -> Dict:
        """Get all data filtered by category"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        result = {
            'twitter_posts': [],
            'twitter_replies': [],
            'reddit_posts': [],
            'reddit_comments': [],
            'articles': []
        }

        # Twitter posts
        cursor.execute('SELECT * FROM twitter_posts WHERE data_category = ?', (category,))
        result['twitter_posts'] = [dict(row) for row in cursor.fetchall()]

        # Twitter replies
        cursor.execute('SELECT * FROM twitter_replies WHERE data_category = ?', (category,))
        result['twitter_replies'] = [dict(row) for row in cursor.fetchall()]

        # Reddit posts
        cursor.execute('SELECT * FROM reddit_posts WHERE data_category = ?', (category,))
        result['reddit_posts'] = [dict(row) for row in cursor.fetchall()]

        # Reddit comments
        cursor.execute('SELECT * FROM reddit_comments WHERE data_category = ?', (category,))
        result['reddit_comments'] = [dict(row) for row in cursor.fetchall()]

        # Articles
        cursor.execute('SELECT * FROM articles WHERE data_category = ?', (category,))
        result['articles'] = [dict(row) for row in cursor.fetchall()]

        conn.close()
        return result

    def get_category_stats(self) -> Dict:
        """Get statistics by data category"""
        conn = self.get_connection()
        cursor = conn.cursor()

        stats = {}

        tables = [
            ('twitter_posts', 'twitter'),
            ('twitter_replies', 'twitter_replies'),
            ('reddit_posts', 'reddit'),
            ('reddit_comments', 'reddit_comments'),
            ('articles', 'bbc'),
            ('weibo_posts', 'weibo')
        ]

        for table, key in tables:
            cursor.execute(f'''
                SELECT data_category, COUNT(*) as count
                FROM {table}
                GROUP BY data_category
            ''')
            results = cursor.fetchall()

            if key not in stats:
                stats[key] = {}

            for row in results:
                category = row[0] if row[0] else 'uncategorized'
                stats[key][category] = row[1]

        conn.close()
        return stats

    def get_stats(self) -> Dict:
        """Get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM reddit_comments')
        reddit_comments_count = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM twitter_replies')
        twitter_replies_count = cursor.fetchone()[0]

        conn.close()

        return {
            'twitter': len(self.get_all_twitter_posts()),
            'twitter_replies': twitter_replies_count,
            'bbc': len(self.get_all_articles()),
            'reddit': len(self.get_all_reddit_posts()),
            'reddit_comments': reddit_comments_count
        }

    def get_date_ranges(self) -> Dict:
        """Get date ranges for all data sources"""
        conn = self.get_connection()
        cursor = conn.cursor()

        ranges = {}

        # Twitter posts
        cursor.execute('''
            SELECT MIN(posted_date), MAX(posted_date), COUNT(*)
            FROM twitter_posts
            WHERE posted_date IS NOT NULL
        ''')
        result = cursor.fetchone()
        if result and result[2] > 0:
            ranges['twitter'] = {
                'earliest': result[0],
                'latest': result[1],
                'count': result[2]
            }

        # BBC articles
        cursor.execute('''
            SELECT MIN(published_date), MAX(published_date), COUNT(*)
            FROM articles
            WHERE published_date IS NOT NULL
        ''')
        result = cursor.fetchone()
        if result and result[2] > 0:
            ranges['bbc'] = {
                'earliest': result[0],
                'latest': result[1],
                'count': result[2]
            }

        # Reddit posts
        cursor.execute('''
            SELECT MIN(posted_date), MAX(posted_date), COUNT(*)
            FROM reddit_posts
            WHERE posted_date IS NOT NULL
        ''')
        result = cursor.fetchone()
        if result and result[2] > 0:
            ranges['reddit'] = {
                'earliest': result[0],
                'latest': result[1],
                'count': result[2]
            }

        # Overall range
        all_dates = []
        for source_data in ranges.values():
            if source_data.get('earliest'):
                all_dates.append(source_data['earliest'])
            if source_data.get('latest'):
                all_dates.append(source_data['latest'])

        if all_dates:
            ranges['overall'] = {
                'earliest': min(all_dates),
                'latest': max(all_dates)
            }

        conn.close()
        return ranges

    def insert_sentiment_analysis(self, analysis_data: Dict) -> bool:
        """Insert sentiment analysis result into database"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT OR REPLACE INTO sentiment_analysis
                (source_type, source_id, content_preview, sentiment, vader_score,
                 textblob_score, confidence, method, analyzed_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                analysis_data['source_type'],
                analysis_data['source_id'],
                analysis_data.get('content_preview', '')[:200],
                analysis_data['sentiment'],
                analysis_data.get('vader_score', 0.0),
                analysis_data.get('textblob_score', 0.0),
                analysis_data.get('confidence', 0.0),
                analysis_data.get('method', 'unknown'),
                datetime.now().isoformat()
            ))

            conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting sentiment analysis: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def insert_statistics_summary(self, summary_data: Dict) -> bool:
        """Insert statistics summary into database"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO statistics_summary
                (report_date, platform, total_posts, positive_count, negative_count,
                 neutral_count, positive_pct, negative_pct, neutral_pct, avg_vader_score,
                 top_keywords, top_topics, created_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                summary_data.get('report_date', datetime.now().date().isoformat()),
                summary_data['platform'],
                summary_data.get('total_posts', 0),
                summary_data.get('positive_count', 0),
                summary_data.get('negative_count', 0),
                summary_data.get('neutral_count', 0),
                summary_data.get('positive_pct', 0.0),
                summary_data.get('negative_pct', 0.0),
                summary_data.get('neutral_pct', 0.0),
                summary_data.get('avg_vader_score', 0.0),
                summary_data.get('top_keywords', ''),
                summary_data.get('top_topics', ''),
                datetime.now().isoformat()
            ))

            conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting statistics summary: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def get_sentiment_stats(self) -> Dict:
        """Get sentiment analysis statistics from database"""
        conn = self.get_connection()
        cursor = conn.cursor()

        stats = {}
        for source_type in ['twitter', 'reddit']:
            cursor.execute('''
                SELECT sentiment, COUNT(*) as count
                FROM sentiment_analysis
                WHERE source_type = ?
                GROUP BY sentiment
            ''', (source_type,))

            rows = cursor.fetchall()
            stats[source_type] = {row[0]: row[1] for row in rows}

        conn.close()
        return stats
