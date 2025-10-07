"""
Chinese sentiment analysis for Weibo delivery robot data
Uses SnowNLP for Chinese text sentiment analysis
"""
from typing import Dict, List, Optional
from database import Database
import re
import os
import time


class ChineseSentimentAnalyzer:
    """Analyze sentiment of Chinese delivery robot content from Weibo"""

    def __init__(self):
        self.db = Database()
        self.snownlp_available = False
        self.jieba_available = False
        self.openai_available = False

        # Try to import Chinese NLP libraries
        try:
            from snownlp import SnowNLP
            self.SnowNLP = SnowNLP
            self.snownlp_available = True
        except ImportError:
            print("Warning: SnowNLP not installed. Run: pip install snownlp")

        try:
            import jieba
            self.jieba = jieba
            self.jieba_available = True
        except ImportError:
            print("Warning: jieba not installed. Run: pip install jieba")

        # Try to import OpenAI for translation
        try:
            from openai import OpenAI
            self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            self.openai_available = True
        except ImportError:
            print("Warning: openai not installed. Run: pip install openai")
        except Exception as e:
            print(f"Warning: OpenAI API key not found or invalid: {e}")

    def clean_chinese_text(self, text: str) -> str:
        """
        Clean Chinese text for analysis

        Args:
            text: Raw Chinese text

        Returns:
            str: Cleaned text
        """
        if not text:
            return ""

        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)

        # Remove mentions (@username)
        text = re.sub(r'@[\u4e00-\u9fa5a-zA-Z0-9_-]+', '', text)

        # Remove hashtags but keep content
        text = re.sub(r'#([^#]+)#', r'\1', text)

        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove emojis and special characters (but keep Chinese punctuation)
        text = re.sub(r'[^\u4e00-\u9fa5\u3000-\u303f\uff00-\uffefa-zA-Z0-9\s。！？，、；：""''（）【】《》…—·]', '', text)

        return text.strip()

    def analyze_text(self, text: str) -> Dict:
        """
        Analyze sentiment of Chinese text using SnowNLP

        Args:
            text: Chinese text to analyze

        Returns:
            dict: Sentiment analysis results with scores and classification
        """
        if not text or len(text.strip()) < 2:
            return {
                'sentiment': 'neutral',
                'score': 0.5,
                'confidence': 0.0,
                'method': 'none'
            }

        result = {
            'sentiment': 'neutral',
            'score': 0.5,
            'confidence': 0.0,
            'method': 'rule-based'
        }

        # Clean text first
        cleaned_text = self.clean_chinese_text(text)
        if not cleaned_text:
            return result

        # SnowNLP analysis
        if self.snownlp_available:
            try:
                s = self.SnowNLP(cleaned_text)
                sentiment_score = s.sentiments  # 0-1 scale: 0=negative, 1=positive

                result['score'] = sentiment_score
                result['method'] = 'snownlp'

                # Classify sentiment based on score
                # Using thresholds: <0.4=negative, 0.4-0.6=neutral, >0.6=positive
                if sentiment_score >= 0.6:
                    result['sentiment'] = 'positive'
                    result['confidence'] = min((sentiment_score - 0.6) / 0.4, 1.0)
                elif sentiment_score <= 0.4:
                    result['sentiment'] = 'negative'
                    result['confidence'] = min((0.4 - sentiment_score) / 0.4, 1.0)
                else:
                    result['sentiment'] = 'neutral'
                    result['confidence'] = 1.0 - abs(sentiment_score - 0.5) * 2

            except Exception as e:
                print(f"SnowNLP analysis error: {e}")
                result = self._rule_based_sentiment(cleaned_text)
        else:
            # Fallback to rule-based
            result = self._rule_based_sentiment(cleaned_text)

        return result

    def _rule_based_sentiment(self, text: str) -> Dict:
        """
        Simple rule-based sentiment analysis for Chinese text as fallback

        Args:
            text: Chinese text to analyze

        Returns:
            dict: Sentiment results
        """
        # Positive keywords for delivery robots (Chinese)
        positive_keywords = [
            '好', '棒', '可爱', '方便', '喜欢', '赞', '厉害', '先进', '智能',
            '酷', '帅', '优秀', '完美', '满意', '高效', '创新', '未来',
            '有趣', '惊喜', '期待', '支持', '好用', '贴心', '温暖'
        ]

        # Negative keywords for delivery robots (Chinese)
        negative_keywords = [
            '差', '烂', '糟', '讨厌', '失望', '垃圾', '问题', '危险', '麻烦',
            '担心', '害怕', '挡路', '慢', '坏', '故障', '失败', '不好',
            '烦人', '吵', '碍事', '恐怖', '恶心', '浪费'
        ]

        pos_count = sum(1 for word in positive_keywords if word in text)
        neg_count = sum(1 for word in negative_keywords if word in text)

        if pos_count > neg_count:
            return {
                'sentiment': 'positive',
                'score': 0.7,
                'confidence': min(pos_count / (pos_count + neg_count + 1), 0.8),
                'method': 'rule-based'
            }
        elif neg_count > pos_count:
            return {
                'sentiment': 'negative',
                'score': 0.3,
                'confidence': min(neg_count / (pos_count + neg_count + 1), 0.8),
                'method': 'rule-based'
            }
        else:
            return {
                'sentiment': 'neutral',
                'score': 0.5,
                'confidence': 0.5,
                'method': 'rule-based'
            }

    def get_weibo_posts(self, data_category: str = 'china_delivery') -> List[Dict]:
        """
        Get Weibo posts by data category

        Args:
            data_category: Category filter (default: 'china_delivery')

        Returns:
            list: List of Weibo posts
        """
        conn = self.db.get_connection()
        conn.row_factory = lambda cursor, row: {
            col[0]: row[idx] for idx, col in enumerate(cursor.description)
        }
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM weibo_posts WHERE data_category = ?', (data_category,))
        posts = cursor.fetchall()
        conn.close()

        return posts

    def analyze_weibo_posts(self, data_category: str = 'china_delivery', save_to_db: bool = False) -> List[Dict]:
        """
        Analyze sentiment of Weibo posts

        Args:
            data_category: Category filter (default: 'china_delivery')
            save_to_db: Whether to save results to database (default: False)

        Returns:
            list: Analysis results with sentiment for each post
        """
        posts = self.get_weibo_posts(data_category)
        results = []

        print(f"Analyzing {len(posts)} Weibo posts...")
        saved_count = 0
        error_count = 0

        for i, post in enumerate(posts):
            content = post.get('content', '')
            sentiment = self.analyze_text(content)

            result = {
                'weibo_id': post.get('weibo_id'),
                'username': post.get('username'),
                'content': content,
                'cleaned_content': self.clean_chinese_text(content),
                'likes': post.get('likes', 0),
                'reposts': post.get('reposts', 0),
                'comments': post.get('comments', 0),
                'posted_date': post.get('posted_date'),
                'keywords': post.get('keywords'),
                'sentiment': sentiment['sentiment'],
                'score': sentiment.get('score', 0.5),
                'confidence': sentiment['confidence'],
                'method': sentiment['method']
            }

            results.append(result)

            # Save to database if requested
            if save_to_db:
                success = self.save_sentiment_to_db(result)
                if success:
                    saved_count += 1
                else:
                    error_count += 1

            # Progress indicator
            if (i + 1) % 500 == 0:
                print(f"  Processed {i + 1}/{len(posts)} posts...")
                if save_to_db:
                    print(f"  Saved to DB: {saved_count}, Errors: {error_count}")

        if save_to_db:
            print(f"\n✅ Database save complete: {saved_count} saved, {error_count} errors")

        return results

    def save_sentiment_to_db(self, result: Dict) -> bool:
        """
        Save sentiment analysis result to database

        Args:
            result: Analysis result dictionary

        Returns:
            bool: True if saved successfully
        """
        analysis_data = {
            'source_type': 'weibo',
            'source_id': result['weibo_id'],
            'content_preview': result['content'][:200],
            'sentiment': result['sentiment'],
            'vader_score': result.get('score', 0.5),  # Use SnowNLP score in vader_score field
            'textblob_score': 0.0,  # Not used for Chinese
            'confidence': result['confidence'],
            'method': result['method']
        }

        return self.db.insert_sentiment_analysis(analysis_data)

    def analyze_and_save_all(self, data_category: str = 'china_delivery') -> Dict:
        """
        Analyze all Weibo posts and save to database, then return summary

        Args:
            data_category: Category filter (default: 'china_delivery')

        Returns:
            dict: Summary statistics
        """
        print("=" * 70)
        print("Weibo Sentiment Analysis - Saving to Database")
        print("=" * 70)

        results = self.analyze_weibo_posts(data_category, save_to_db=True)

        # Calculate summary
        summary = self.get_sentiment_summary(data_category)

        return summary

    def get_sentiment_summary(self, data_category: str = 'china_delivery') -> Dict:
        """
        Get overall sentiment statistics for Weibo posts

        Args:
            data_category: Category filter (default: 'china_delivery')

        Returns:
            dict: Sentiment statistics
        """
        results = self.analyze_weibo_posts(data_category)

        positive = sum(1 for item in results if item['sentiment'] == 'positive')
        negative = sum(1 for item in results if item['sentiment'] == 'negative')
        neutral = sum(1 for item in results if item['sentiment'] == 'neutral')
        total = len(results)

        avg_score = sum(item.get('score', 0.5) for item in results) / total if total > 0 else 0.5
        avg_confidence = sum(item.get('confidence', 0) for item in results) / total if total > 0 else 0

        return {
            'total': total,
            'positive': positive,
            'negative': negative,
            'neutral': neutral,
            'positive_pct': (positive / total * 100) if total > 0 else 0,
            'negative_pct': (negative / total * 100) if total > 0 else 0,
            'neutral_pct': (neutral / total * 100) if total > 0 else 0,
            'avg_score': avg_score,
            'avg_confidence': avg_confidence,
            'method': 'snownlp' if self.snownlp_available else 'rule-based'
        }

    def get_top_posts_by_sentiment(self, sentiment_type: str = 'positive',
                                   limit: int = 10,
                                   data_category: str = 'china_delivery') -> List[Dict]:
        """
        Get top posts by sentiment type, sorted by engagement

        Args:
            sentiment_type: 'positive', 'negative', or 'neutral'
            limit: Number of posts to return
            data_category: Category filter

        Returns:
            list: Top posts sorted by likes + reposts
        """
        results = self.analyze_weibo_posts(data_category)

        # Filter by sentiment
        filtered = [r for r in results if r['sentiment'] == sentiment_type]

        # Sort by engagement (likes + reposts)
        sorted_posts = sorted(
            filtered,
            key=lambda x: x.get('likes', 0) + x.get('reposts', 0),
            reverse=True
        )

        return sorted_posts[:limit]

    def get_sentiment_summary_from_db(self) -> Dict:
        """
        Get sentiment summary from database (much faster than re-analyzing)

        Returns:
            dict: Sentiment statistics from saved analysis
        """
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get stats from sentiment_analysis table
        cursor.execute("""
            SELECT
                sentiment,
                COUNT(*) as count,
                AVG(vader_score) as avg_score,
                AVG(confidence) as avg_confidence
            FROM sentiment_analysis
            WHERE source_type = 'weibo'
            GROUP BY sentiment
        """)
        results = cursor.fetchall()
        conn.close()

        # Build summary
        stats = {'positive': 0, 'negative': 0, 'neutral': 0}
        total = 0
        total_score = 0
        total_confidence = 0

        for sentiment, count, avg_score, avg_conf in results:
            stats[sentiment] = count
            total += count
            total_score += avg_score * count
            total_confidence += avg_conf * count

        return {
            'total': total,
            'positive': stats['positive'],
            'negative': stats['negative'],
            'neutral': stats['neutral'],
            'positive_pct': (stats['positive'] / total * 100) if total > 0 else 0,
            'negative_pct': (stats['negative'] / total * 100) if total > 0 else 0,
            'neutral_pct': (stats['neutral'] / total * 100) if total > 0 else 0,
            'avg_score': (total_score / total) if total > 0 else 0.5,
            'avg_confidence': (total_confidence / total) if total > 0 else 0,
            'method': 'snownlp' if self.snownlp_available else 'rule-based'
        }

    def get_top_posts_by_sentiment_from_db(self, sentiment_type: str = 'positive', limit: int = 10) -> List[Dict]:
        """
        Get top posts from database by sentiment (much faster than re-analyzing)

        Args:
            sentiment_type: 'positive', 'negative', or 'neutral'
            limit: Number of posts to return

        Returns:
            list: Top posts sorted by likes + reposts
        """
        conn = self.db.get_connection()
        conn.row_factory = lambda cursor, row: {
            col[0]: row[idx] for idx, col in enumerate(cursor.description)
        }
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                w.weibo_id,
                w.username,
                w.content,
                w.likes,
                w.reposts,
                w.comments,
                w.posted_date,
                w.keywords,
                s.sentiment,
                s.vader_score as score,
                s.confidence,
                s.method,
                (w.likes + w.reposts) as engagement,
                w.translated_content
            FROM weibo_posts w
            INNER JOIN sentiment_analysis s ON w.weibo_id = s.source_id
            WHERE s.source_type = 'weibo' AND s.sentiment = ?
            ORDER BY engagement DESC
            LIMIT ?
        """, (sentiment_type, limit))

        posts = cursor.fetchall()
        conn.close()

        return posts

    def translate_to_english(self, chinese_text: str, retry_count: int = 3) -> Optional[str]:
        """
        Translate Chinese text to English using OpenAI GPT

        Args:
            chinese_text: Chinese text to translate
            retry_count: Number of retries on failure

        Returns:
            str: English translation or None on failure
        """
        if not self.openai_available:
            print("OpenAI not available. Cannot translate.")
            return None

        if not chinese_text or len(chinese_text.strip()) < 2:
            return ""

        for attempt in range(retry_count):
            try:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o",  # Best quality translation
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a professional translator specializing in Chinese to English translation. Translate social media posts naturally while preserving the original meaning and tone. Pay special attention to Chinese idioms, slang, and delivery robot terminology."
                        },
                        {
                            "role": "user",
                            "content": f"Translate this Chinese text to English:\n\n{chinese_text}"
                        }
                    ],
                    temperature=0.3,  # Lower temperature for more consistent translations
                    max_tokens=500
                )

                translation = response.choices[0].message.content.strip()
                return translation

            except Exception as e:
                print(f"Translation error (attempt {attempt + 1}/{retry_count}): {e}")
                if attempt < retry_count - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    return None

        return None

    def translate_weibo_post(self, weibo_id: str) -> bool:
        """
        Translate a single Weibo post and save to database

        Args:
            weibo_id: Weibo post ID

        Returns:
            bool: True if successful
        """
        # Get post content
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT content FROM weibo_posts WHERE weibo_id = ?", (weibo_id,))
        result = cursor.fetchone()

        if not result:
            conn.close()
            return False

        content = result[0]
        translation = self.translate_to_english(content)

        if translation:
            cursor.execute(
                "UPDATE weibo_posts SET translated_content = ? WHERE weibo_id = ?",
                (translation, weibo_id)
            )
            conn.commit()
            conn.close()
            return True

        conn.close()
        return False

    def translate_all_weibo_posts(self, batch_size: int = 10, delay: float = 1.0) -> Dict:
        """
        Translate all Weibo posts that don't have translations yet

        Args:
            batch_size: Process this many posts before showing progress
            delay: Delay between API calls (seconds) to avoid rate limits

        Returns:
            dict: Translation statistics
        """
        print("=" * 70)
        print("Weibo Posts Translation (Chinese → English)")
        print("=" * 70)

        # Get posts without translations (only filtered/analyzed posts)
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT w.weibo_id, w.content
            FROM weibo_posts w
            INNER JOIN sentiment_analysis s ON w.weibo_id = s.source_id
            WHERE s.source_type = 'weibo'
            AND (w.translated_content IS NULL OR w.translated_content = '')
            AND w.data_category = 'china_delivery'
        """)
        posts = cursor.fetchall()
        conn.close()

        total = len(posts)
        print(f"\nFound {total} posts to translate")

        if total == 0:
            print("✅ All posts already translated!")
            return {'total': 0, 'translated': 0, 'failed': 0}

        translated = 0
        failed = 0
        start_time = time.time()

        for i, (weibo_id, content) in enumerate(posts, 1):
            # Translate
            translation = self.translate_to_english(content)

            if translation:
                # Save to database
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE weibo_posts SET translated_content = ? WHERE weibo_id = ?",
                    (translation, weibo_id)
                )
                conn.commit()
                conn.close()
                translated += 1
            else:
                failed += 1

            # Progress update
            if i % batch_size == 0:
                elapsed = time.time() - start_time
                rate = i / elapsed
                eta = (total - i) / rate if rate > 0 else 0
                print(f"Progress: {i}/{total} ({i/total*100:.1f}%) - "
                      f"Translated: {translated}, Failed: {failed} - "
                      f"Rate: {rate:.1f}/sec - ETA: {eta/60:.1f} min")

            # Rate limiting
            time.sleep(delay)

        elapsed = time.time() - start_time
        print(f"\n{'='*70}")
        print("TRANSLATION COMPLETE")
        print(f"{'='*70}")
        print(f"Time: {elapsed/60:.1f} minutes")
        print(f"Total: {total}")
        print(f"Translated: {translated}")
        print(f"Failed: {failed}")
        print(f"Success rate: {translated/total*100:.1f}%")

        return {
            'total': total,
            'translated': translated,
            'failed': failed,
            'elapsed_minutes': elapsed / 60
        }


if __name__ == '__main__':
    analyzer = ChineseSentimentAnalyzer()

    if not analyzer.snownlp_available:
        print("\n⚠️  SnowNLP not installed!")
        print("Install with: pip install snownlp")
        print("Using rule-based fallback method...\n")

    print("=" * 70)
    print("Weibo Sentiment Analysis Summary (Chinese)")
    print("=" * 70)

    summary = analyzer.get_sentiment_summary()

    print(f"\nTotal analyzed: {summary['total']}")
    print(f"Positive: {summary['positive']} ({summary['positive_pct']:.1f}%)")
    print(f"Negative: {summary['negative']} ({summary['negative_pct']:.1f}%)")
    print(f"Neutral:  {summary['neutral']} ({summary['neutral_pct']:.1f}%)")
    print(f"Average score: {summary['avg_score']:.3f} (0=negative, 1=positive)")
    print(f"Average confidence: {summary['avg_confidence']:.3f}")
    print(f"Method: {summary['method']}")

    print("\n" + "=" * 70)
    print("\nTop 5 Most Positive Posts (by engagement):")
    print("-" * 70)

    top_positive = analyzer.get_top_posts_by_sentiment('positive', limit=5)
    for i, post in enumerate(top_positive, 1):
        print(f"\n{i}. [{post['username']}] ({post['keywords']})")
        content_preview = post['content'][:80] + "..." if len(post['content']) > 80 else post['content']
        print(f"   {content_preview}")
        print(f"   Sentiment: {post['sentiment'].upper()} (score: {post['score']:.2f}, confidence: {post['confidence']:.2f})")
        print(f"   Engagement: {post['likes']} likes, {post['reposts']} reposts, {post['comments']} comments")

    print("\n" + "=" * 70)
    print("\nTop 5 Most Negative Posts (by engagement):")
    print("-" * 70)

    top_negative = analyzer.get_top_posts_by_sentiment('negative', limit=5)
    for i, post in enumerate(top_negative, 1):
        print(f"\n{i}. [{post['username']}] ({post['keywords']})")
        content_preview = post['content'][:80] + "..." if len(post['content']) > 80 else post['content']
        print(f"   {content_preview}")
        print(f"   Sentiment: {post['sentiment'].upper()} (score: {post['score']:.2f}, confidence: {post['confidence']:.2f})")
        print(f"   Engagement: {post['likes']} likes, {post['reposts']} reposts, {post['comments']} comments")

    print("\n" + "=" * 70)
