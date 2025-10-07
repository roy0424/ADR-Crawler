"""
Keyword and topic extraction for delivery robot data
Identifies common themes and concerns in the discussion
"""
from typing import Dict, List, Tuple
from collections import Counter
import re
from data_processor import DataProcessor


class KeywordExtractor:
    """Extract keywords and topics from delivery robot content"""

    # Topic categories and their keywords
    TOPIC_KEYWORDS = {
        'technology': [
            'ai', 'autonomous', 'sensor', 'lidar', 'radar', 'camera', 'navigation',
            'mapping', 'software', 'algorithm', 'machine learning', 'computer vision',
            'battery', 'electric', 'gps', 'automation'
        ],
        'safety': [
            'safe', 'safety', 'dangerous', 'accident', 'crash', 'collision', 'hazard',
            'pedestrian', 'sidewalk', 'traffic', 'obstacle', 'risk', 'menace', 'threat',
            'injury', 'damage', 'vandalism', 'stolen', 'theft', 'security'
        ],
        'convenience': [
            'convenient', 'easy', 'fast', 'quick', 'efficient', 'contactless',
            'delivery', 'service', 'order', 'food', 'package', 'grocery',
            '24/7', 'available', 'accessible', 'reliable'
        ],
        'economy': [
            'job', 'employment', 'worker', 'unemployment', 'cost', 'price',
            'expensive', 'cheap', 'affordable', 'profit', 'revenue', 'business',
            'investment', 'stock', 'market', 'economy', 'wage', 'labor'
        ],
        'user_experience': [
            'cool', 'cute', 'adorable', 'funny', 'weird', 'interesting', 'amazing',
            'love', 'like', 'hate', 'annoying', 'frustrating', 'confusing',
            'experience', 'first time', 'saw', 'encountered', 'met'
        ],
        'regulation': [
            'law', 'legal', 'illegal', 'regulation', 'permit', 'license',
            'government', 'city', 'ban', 'allow', 'restrict', 'policy',
            'pedestrian', 'classify', 'legislation', 'approve'
        ],
        'companies': [
            'doordash', 'dot', 'serve', 'robotics', 'starship', 'kiwibot',
            'nuro', 'amazon', 'scout', 'fedex', 'uber', 'postmates',
            'grubhub', 'dominos', 'pizza hut'
        ]
    }

    # Common stopwords to exclude
    STOPWORDS = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
        'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that',
        'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
        'my', 'your', 'his', 'her', 'its', 'our', 'their', 'me', 'him',
        'them', 'what', 'which', 'who', 'when', 'where', 'why', 'how',
        'all', 'each', 'every', 'both', 'few', 'more', 'most', 'other',
        'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so',
        'than', 'too', 'very', 'just', 'also', 'really', 'get', 'got'
    }

    def __init__(self):
        self.processor = DataProcessor()

    def extract_words(self, text: str, min_length: int = 3) -> List[str]:
        """
        Extract meaningful words from text

        Args:
            text: Text to process
            min_length: Minimum word length

        Returns:
            list: List of words
        """
        if not text:
            return []

        # Convert to lowercase
        text = text.lower()

        # Extract words (alphanumeric + hyphens)
        words = re.findall(r'\b[a-z][a-z0-9\-]*\b', text)

        # Filter stopwords and short words
        words = [w for w in words if w not in self.STOPWORDS and len(w) >= min_length]

        return words

    def get_top_keywords(self, texts: List[str], top_n: int = 50) -> List[Tuple[str, int]]:
        """
        Get most common keywords from texts

        Args:
            texts: List of text strings
            top_n: Number of top keywords to return

        Returns:
            list: List of (keyword, count) tuples
        """
        all_words = []
        for text in texts:
            all_words.extend(self.extract_words(text))

        counter = Counter(all_words)
        return counter.most_common(top_n)

    def categorize_by_topic(self, text: str) -> List[str]:
        """
        Categorize text by topic

        Args:
            text: Text to categorize

        Returns:
            list: List of matching topic categories
        """
        text_lower = text.lower()
        topics = []

        for topic, keywords in self.TOPIC_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    topics.append(topic)
                    break  # One match per topic is enough

        return topics

    def analyze_twitter_posts(self, data_category: str = 'robot_delivery_filtered') -> Dict:
        """Analyze keywords in Twitter posts by category"""
        posts = self.processor.get_by_category_twitter_posts(data_category)

        texts = [p.get('cleaned_content', p.get('content', '')) for p in posts]
        keywords = self.get_top_keywords(texts)

        # Categorize by topic
        topic_counts = Counter()
        for post in posts:
            content = post.get('cleaned_content', post.get('content', ''))
            topics = self.categorize_by_topic(content)
            topic_counts.update(topics)

        return {
            'total_posts': len(posts),
            'top_keywords': keywords[:30],
            'topic_distribution': dict(topic_counts)
        }

    def analyze_reddit_posts(self, data_category: str = 'robot_delivery_filtered') -> Dict:
        """Analyze keywords in Reddit posts by category"""
        posts = self.processor.get_by_category_reddit_posts(data_category)

        # Combine title and content
        texts = []
        for p in posts:
            title = p.get('cleaned_title', p.get('title', ''))
            content = p.get('cleaned_content', p.get('content', ''))
            texts.append(f"{title}. {content}")

        keywords = self.get_top_keywords(texts)

        # Categorize by topic
        topic_counts = Counter()
        for text in texts:
            topics = self.categorize_by_topic(text)
            topic_counts.update(topics)

        return {
            'total_posts': len(posts),
            'top_keywords': keywords[:30],
            'topic_distribution': dict(topic_counts)
        }

    def get_sentiment_by_topic(self, data_category: str = 'robot_delivery_filtered') -> Dict:
        """Analyze sentiment distribution for each topic category"""
        from sentiment_analyzer import SentimentAnalyzer

        analyzer = SentimentAnalyzer()

        # Get analyzed posts
        twitter_posts = analyzer.analyze_twitter_posts(data_category)
        reddit_posts = analyzer.analyze_reddit_posts(data_category)

        all_posts = twitter_posts + reddit_posts

        # Initialize topic sentiment counters
        topic_sentiments = {topic: {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0}
                           for topic in self.TOPIC_KEYWORDS.keys()}

        # Count sentiments per topic
        for post in all_posts:
            content = post.get('content', '')
            sentiment = post.get('sentiment', 'neutral')
            topics = self.categorize_by_topic(content)

            for topic in topics:
                topic_sentiments[topic][sentiment] += 1
                topic_sentiments[topic]['total'] += 1

        # Calculate percentages
        for topic, counts in topic_sentiments.items():
            total = counts['total']
            if total > 0:
                counts['positive_pct'] = counts['positive'] / total * 100
                counts['negative_pct'] = counts['negative'] / total * 100
                counts['neutral_pct'] = counts['neutral'] / total * 100

        return topic_sentiments

    def find_common_phrases(self, texts: List[str], n: int = 2, top_n: int = 20) -> List[Tuple[str, int]]:
        """
        Find common n-gram phrases

        Args:
            texts: List of texts
            n: N-gram size (2 for bigrams, 3 for trigrams)
            top_n: Number of top phrases to return

        Returns:
            list: List of (phrase, count) tuples
        """
        phrases = []

        for text in texts:
            words = self.extract_words(text, min_length=2)

            # Create n-grams
            for i in range(len(words) - n + 1):
                phrase = ' '.join(words[i:i+n])
                phrases.append(phrase)

        counter = Counter(phrases)
        return counter.most_common(top_n)


if __name__ == '__main__':
    extractor = KeywordExtractor()

    print("=" * 70)
    print("Keyword and Topic Analysis")
    print("=" * 70)

    # Analyze Twitter
    print("\n📱 TWITTER POSTS:")
    print("-" * 70)
    twitter_analysis = extractor.analyze_twitter_posts()
    print(f"Total posts analyzed: {twitter_analysis['total_posts']}")

    print("\nTop Keywords:")
    for i, (keyword, count) in enumerate(twitter_analysis['top_keywords'][:15], 1):
        print(f"  {i:2d}. {keyword:20s} ({count:3d} mentions)")

    print("\nTopic Distribution:")
    sorted_topics = sorted(twitter_analysis['topic_distribution'].items(),
                          key=lambda x: x[1], reverse=True)
    for topic, count in sorted_topics:
        print(f"  {topic:20s}: {count:3d} posts")

    # Analyze Reddit
    print("\n\n💬 REDDIT POSTS:")
    print("-" * 70)
    reddit_analysis = extractor.analyze_reddit_posts()
    print(f"Total posts analyzed: {reddit_analysis['total_posts']}")

    print("\nTop Keywords:")
    for i, (keyword, count) in enumerate(reddit_analysis['top_keywords'][:15], 1):
        print(f"  {i:2d}. {keyword:20s} ({count:3d} mentions)")

    print("\nTopic Distribution:")
    sorted_topics = sorted(reddit_analysis['topic_distribution'].items(),
                          key=lambda x: x[1], reverse=True)
    for topic, count in sorted_topics:
        print(f"  {topic:20s}: {count:3d} posts")

    # Sentiment by topic
    print("\n\n📊 SENTIMENT BY TOPIC:")
    print("-" * 70)
    topic_sentiments = extractor.get_sentiment_by_topic()

    sorted_topics = sorted(topic_sentiments.items(),
                          key=lambda x: x[1]['total'], reverse=True)

    for topic, sentiments in sorted_topics:
        if sentiments['total'] > 0:
            print(f"\n{topic.upper()} ({sentiments['total']} posts):")
            print(f"  ✅ Positive: {sentiments['positive']:3d} ({sentiments['positive_pct']:.1f}%)")
            print(f"  ❌ Negative: {sentiments['negative']:3d} ({sentiments['negative_pct']:.1f}%)")
            print(f"  ⚪ Neutral:  {sentiments['neutral']:3d} ({sentiments['neutral_pct']:.1f}%)")

    # Common phrases
    print("\n\n🔤 COMMON PHRASES:")
    print("-" * 70)

    # Get all texts
    twitter_posts = extractor.processor.get_by_category_twitter_posts('robot_delivery_filtered')
    reddit_posts = extractor.processor.get_by_category_reddit_posts('robot_delivery_filtered')

    all_texts = []
    all_texts.extend([p.get('cleaned_content', p.get('content', '')) for p in twitter_posts])
    for p in reddit_posts:
        title = p.get('cleaned_title', p.get('title', ''))
        content = p.get('cleaned_content', p.get('content', ''))
        all_texts.append(f"{title}. {content}")

    bigrams = extractor.find_common_phrases(all_texts, n=2, top_n=15)
    print("\nTop Bigrams (2-word phrases):")
    for i, (phrase, count) in enumerate(bigrams, 1):
        print(f"  {i:2d}. {phrase:30s} ({count:3d} times)")

    print("\n" + "=" * 70)
