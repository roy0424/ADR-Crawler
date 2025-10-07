"""
Sentiment analysis for delivery robot data
Uses VADER and TextBlob for English text sentiment analysis
"""
from typing import Dict, List, Optional
from data_processor import DataProcessor
from database import Database
import re


class SentimentAnalyzer:
    """Analyze sentiment of delivery robot related content"""

    def __init__(self):
        self.processor = DataProcessor()
        self.db = Database()
        self.vader_available = False
        self.textblob_available = False

        # Try to import sentiment analysis libraries
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            self.vader = SentimentIntensityAnalyzer()
            self.vader_available = True
        except ImportError:
            print("Warning: vaderSentiment not installed. Run: pip install vaderSentiment")

        try:
            from textblob import TextBlob
            self.TextBlob = TextBlob
            self.textblob_available = True
        except ImportError:
            print("Warning: textblob not installed. Run: pip install textblob")

    def analyze_text(self, text: str) -> Dict:
        """
        Analyze sentiment of a single text

        Args:
            text: Text to analyze

        Returns:
            dict: Sentiment analysis results with scores and classification
        """
        if not text or len(text.strip()) < 3:
            return {
                'sentiment': 'neutral',
                'vader_score': 0.0,
                'textblob_score': 0.0,
                'confidence': 0.0,
                'method': 'none'
            }

        result = {
            'sentiment': 'neutral',
            'vader_score': 0.0,
            'textblob_score': 0.0,
            'confidence': 0.0,
            'method': 'rule-based'
        }

        # VADER analysis (better for social media text)
        if self.vader_available:
            vader_scores = self.vader.polarity_scores(text)
            result['vader_score'] = vader_scores['compound']
            result['vader_pos'] = vader_scores['pos']
            result['vader_neg'] = vader_scores['neg']
            result['vader_neu'] = vader_scores['neu']
            result['method'] = 'vader'

        # TextBlob analysis (more general)
        if self.textblob_available:
            blob = self.TextBlob(text)
            result['textblob_score'] = blob.sentiment.polarity
            result['textblob_subjectivity'] = blob.sentiment.subjectivity
            if not self.vader_available:
                result['method'] = 'textblob'

        # Determine final sentiment
        if self.vader_available:
            # Use VADER as primary (better for social media)
            compound = result['vader_score']
            if compound >= 0.05:
                result['sentiment'] = 'positive'
                result['confidence'] = min(abs(compound), 1.0)
            elif compound <= -0.05:
                result['sentiment'] = 'negative'
                result['confidence'] = min(abs(compound), 1.0)
            else:
                result['sentiment'] = 'neutral'
                result['confidence'] = 1.0 - abs(compound)
        elif self.textblob_available:
            # Fallback to TextBlob
            polarity = result['textblob_score']
            if polarity > 0.1:
                result['sentiment'] = 'positive'
                result['confidence'] = min(abs(polarity), 1.0)
            elif polarity < -0.1:
                result['sentiment'] = 'negative'
                result['confidence'] = min(abs(polarity), 1.0)
            else:
                result['sentiment'] = 'neutral'
                result['confidence'] = 1.0 - abs(polarity)
        else:
            # Rule-based fallback
            result = self._rule_based_sentiment(text)

        return result

    def _rule_based_sentiment(self, text: str) -> Dict:
        """
        Simple rule-based sentiment analysis as fallback

        Args:
            text: Text to analyze

        Returns:
            dict: Sentiment results
        """
        text_lower = text.lower()

        # Positive keywords for delivery robots
        positive_keywords = [
            'love', 'amazing', 'great', 'awesome', 'cool', 'innovative',
            'convenient', 'helpful', 'efficient', 'future', 'cute', 'adorable',
            'impressive', 'excellent', 'wonderful', 'fantastic', 'brilliant',
            'revolutionary', 'game-changer', 'excited', 'fascinating'
        ]

        # Negative keywords for delivery robots
        negative_keywords = [
            'hate', 'terrible', 'awful', 'dangerous', 'stupid', 'useless',
            'annoying', 'problem', 'concern', 'worried', 'scary', 'threat',
            'job loss', 'unemployment', 'obstacle', 'accident', 'crash',
            'broken', 'failure', 'disaster', 'nightmare', 'creepy'
        ]

        pos_count = sum(1 for word in positive_keywords if word in text_lower)
        neg_count = sum(1 for word in negative_keywords if word in text_lower)

        if pos_count > neg_count:
            return {
                'sentiment': 'positive',
                'vader_score': 0.0,
                'textblob_score': 0.0,
                'confidence': min(pos_count / (pos_count + neg_count + 1), 0.8),
                'method': 'rule-based'
            }
        elif neg_count > pos_count:
            return {
                'sentiment': 'negative',
                'vader_score': 0.0,
                'textblob_score': 0.0,
                'confidence': min(neg_count / (pos_count + neg_count + 1), 0.8),
                'method': 'rule-based'
            }
        else:
            return {
                'sentiment': 'neutral',
                'vader_score': 0.0,
                'textblob_score': 0.0,
                'confidence': 0.5,
                'method': 'rule-based'
            }

    def analyze_twitter_posts(self, data_category: str = 'robot_delivery_filtered') -> List[Dict]:
        """Analyze sentiment of filtered Twitter posts by category (English only)"""
        posts = self.processor.get_by_category_twitter_posts(data_category)
        results = []

        for post in posts:
            content = post.get('cleaned_content', post.get('content', ''))
            sentiment = self.analyze_text(content)

            results.append({
                'tweet_id': post.get('tweet_id'),
                'username': post.get('username'),
                'content': content,
                'likes': post.get('likes', 0),
                'retweets': post.get('retweets', 0),
                'posted_date': post.get('posted_date'),
                'sentiment': sentiment['sentiment'],
                'vader_score': sentiment.get('vader_score', 0.0),
                'textblob_score': sentiment.get('textblob_score', 0.0),
                'confidence': sentiment['confidence'],
                'method': sentiment['method']
            })

        return results

    def analyze_reddit_posts(self, data_category: str = 'robot_delivery_filtered') -> List[Dict]:
        """Analyze sentiment of filtered Reddit posts by category"""
        posts = self.processor.get_by_category_reddit_posts(data_category)
        results = []

        for post in posts:
            # Analyze both title and content
            title = post.get('cleaned_title', post.get('title', ''))
            content = post.get('cleaned_content', post.get('content', ''))
            combined_text = f"{title}. {content}"

            sentiment = self.analyze_text(combined_text)

            results.append({
                'post_id': post.get('post_id'),
                'subreddit': post.get('subreddit'),
                'title': title,
                'content': content,
                'score': post.get('score', 0),
                'num_comments': post.get('num_comments', 0),
                'posted_date': post.get('posted_date'),
                'sentiment': sentiment['sentiment'],
                'vader_score': sentiment.get('vader_score', 0.0),
                'textblob_score': sentiment.get('textblob_score', 0.0),
                'confidence': sentiment['confidence'],
                'method': sentiment['method']
            })

        return results

    def analyze_twitter_replies(self, data_category: str = 'robot_delivery_filtered') -> List[Dict]:
        """Analyze sentiment of filtered Twitter replies by category"""
        replies = self.processor.get_by_category_twitter_replies(data_category)
        results = []

        for reply in replies:
            content = reply.get('cleaned_content', reply.get('content', ''))
            sentiment = self.analyze_text(content)

            results.append({
                'reply_id': reply.get('reply_id'),
                'tweet_id': reply.get('tweet_id'),
                'username': reply.get('username'),
                'content': content,
                'sentiment': sentiment['sentiment'],
                'vader_score': sentiment.get('vader_score', 0.0),
                'confidence': sentiment['confidence']
            })

        return results

    def analyze_reddit_comments(self, data_category: str = 'robot_delivery_filtered') -> List[Dict]:
        """Analyze sentiment of filtered Reddit comments by category"""
        comments = self.processor.get_by_category_reddit_comments(data_category)
        results = []

        for comment in comments:
            content = comment.get('cleaned_content', comment.get('content', ''))
            sentiment = self.analyze_text(content)

            results.append({
                'comment_id': comment.get('comment_id'),
                'post_id': comment.get('post_id'),
                'author': comment.get('author'),
                'content': content,
                'score': comment.get('score', 0),
                'sentiment': sentiment['sentiment'],
                'vader_score': sentiment.get('vader_score', 0.0),
                'confidence': sentiment['confidence']
            })

        return results

    def get_sentiment_summary(self) -> Dict:
        """Get overall sentiment statistics"""
        twitter_posts = self.analyze_twitter_posts()
        reddit_posts = self.analyze_reddit_posts()
        twitter_replies = self.analyze_twitter_replies()
        reddit_comments = self.analyze_reddit_comments()

        def count_sentiments(items):
            positive = sum(1 for item in items if item['sentiment'] == 'positive')
            negative = sum(1 for item in items if item['sentiment'] == 'negative')
            neutral = sum(1 for item in items if item['sentiment'] == 'neutral')
            total = len(items)

            return {
                'total': total,
                'positive': positive,
                'negative': negative,
                'neutral': neutral,
                'positive_pct': (positive / total * 100) if total > 0 else 0,
                'negative_pct': (negative / total * 100) if total > 0 else 0,
                'neutral_pct': (neutral / total * 100) if total > 0 else 0,
                'avg_vader_score': sum(item.get('vader_score', 0) for item in items) / total if total > 0 else 0
            }

        return {
            'twitter_posts': count_sentiments(twitter_posts),
            'reddit_posts': count_sentiments(reddit_posts),
            'twitter_replies': count_sentiments(twitter_replies),
            'reddit_comments': count_sentiments(reddit_comments)
        }


if __name__ == '__main__':
    analyzer = SentimentAnalyzer()

    if not analyzer.vader_available and not analyzer.textblob_available:
        print("\n⚠️  No sentiment analysis libraries installed!")
        print("Install with: pip install vaderSentiment textblob")
        print("Using rule-based fallback method...\n")

    print("=" * 70)
    print("Sentiment Analysis Summary")
    print("=" * 70)

    summary = analyzer.get_sentiment_summary()

    for platform, stats in summary.items():
        print(f"\n{platform.upper().replace('_', ' ')}:")
        print(f"  Total analyzed: {stats['total']}")
        print(f"  Positive: {stats['positive']} ({stats['positive_pct']:.1f}%)")
        print(f"  Negative: {stats['negative']} ({stats['negative_pct']:.1f}%)")
        print(f"  Neutral:  {stats['neutral']} ({stats['neutral_pct']:.1f}%)")
        if stats['total'] > 0:
            print(f"  Average VADER score: {stats['avg_vader_score']:.3f}")

    print("\n" + "=" * 70)

    # Show some examples
    print("\nSample Twitter Post Analysis:")
    print("-" * 70)
    twitter_results = analyzer.analyze_twitter_posts()
    for post in twitter_results[:5]:
        print(f"\nContent: {post['content'][:100]}...")
        print(f"Sentiment: {post['sentiment'].upper()} (confidence: {post['confidence']:.2f})")
        print(f"Likes: {post['likes']}, Retweets: {post['retweets']}")
        if post.get('vader_score') != 0:
            print(f"VADER score: {post['vader_score']:.3f}")

    print("\n" + "=" * 70)
