"""
Concern and positive feature analysis for delivery robots
Categorizes specific concerns and positive features from sentiment data
"""
from typing import Dict, List, Tuple
from sentiment_analyzer import SentimentAnalyzer


class ConcernFeatureAnalyzer:
    """Analyze specific concerns and positive features"""

    CONCERN_CATEGORIES = {
        '도난/파손': ['steal', 'theft', 'stolen', 'vandal', 'destroy', 'kick', 'attack', 'loot', 'rob', 'break'],
        '안전': ['dangerous', 'unsafe', 'accident', 'crash', 'collision', 'pedestrian', 'menace', 'hit', 'injury', 'kill'],
        '신뢰성': ['fail', 'broken', 'stuck', 'error', 'malfunction', 'wrong', 'lost', 'problem'],
        '접근성': ['sidewalk', 'block', 'obstacle', 'wheelchair', 'disability', 'narrow', 'path'],
        '일자리': ['job', 'unemployment', 'replace', 'took our jobs', 'layoff', 'worker', 'fired'],
        '프라이버시': ['privacy', 'surveillance', 'camera', 'spy', 'track', 'data']
    }

    POSITIVE_FEATURES = {
        '귀여움/디자인': ['cute', 'adorable', 'cool', 'love', 'look', 'design', 'funny'],
        '친환경': ['eco', 'green', 'sustainable', 'environment', 'electric', 'clean'],
        '혁신/기술': ['innovative', 'future', 'technology', 'advanced', 'revolutionary', 'amazing', 'cool tech'],
        '편의성': ['convenient', 'easy', 'simple', 'fast', 'quick', '24/7', 'contactless', 'efficient'],
        '신뢰성': ['reliable', 'works well', 'accurate', 'on time', 'perfect', 'great']
    }

    def __init__(self):
        self.analyzer = SentimentAnalyzer()

    def analyze_concerns(self, data_category: str = 'robot_delivery_filtered') -> Dict:
        """Analyze specific concerns from negative sentiment items"""
        # Get all negative items
        twitter_posts = self.analyzer.analyze_twitter_posts(data_category)
        reddit_posts = self.analyzer.analyze_reddit_posts(data_category)
        twitter_replies = self.analyzer.analyze_twitter_replies(data_category)
        reddit_comments = self.analyzer.analyze_reddit_comments(data_category)

        all_negative = (
            [p for p in twitter_posts if p['sentiment'] == 'negative'] +
            [p for p in reddit_posts if p['sentiment'] == 'negative'] +
            [p for p in twitter_replies if p['sentiment'] == 'negative'] +
            [p for p in reddit_comments if p['sentiment'] == 'negative']
        )

        total_negative = len(all_negative)
        concern_results = {}

        for category, keywords in self.CONCERN_CATEGORIES.items():
            count = 0
            examples = []

            for item in all_negative:
                content = item.get('content', '').lower()
                title = item.get('title', '').lower()
                text = content + ' ' + title

                if any(kw in text for kw in keywords):
                    count += 1
                    if len(examples) < 3:
                        examples.append({
                            'text': (content or title)[:200],
                            'source': 'twitter' if 'tweet_id' in item or 'reply_id' in item else 'reddit'
                        })

            concern_results[category] = {
                'count': count,
                'percentage': (count / total_negative * 100) if total_negative > 0 else 0,
                'examples': examples
            }

        return {
            'total_negative': total_negative,
            'concerns': concern_results
        }

    def analyze_positive_features(self, data_category: str = 'robot_delivery_filtered') -> Dict:
        """Analyze positive features from positive sentiment items"""
        # Get all positive items
        twitter_posts = self.analyzer.analyze_twitter_posts(data_category)
        reddit_posts = self.analyzer.analyze_reddit_posts(data_category)
        twitter_replies = self.analyzer.analyze_twitter_replies(data_category)
        reddit_comments = self.analyzer.analyze_reddit_comments(data_category)

        all_positive = (
            [p for p in twitter_posts if p['sentiment'] == 'positive'] +
            [p for p in reddit_posts if p['sentiment'] == 'positive'] +
            [p for p in twitter_replies if p['sentiment'] == 'positive'] +
            [p for p in reddit_comments if p['sentiment'] == 'positive']
        )

        total_positive = len(all_positive)
        feature_results = {}

        for feature, keywords in self.POSITIVE_FEATURES.items():
            count = 0
            examples = []

            for item in all_positive:
                content = item.get('content', '').lower()
                title = item.get('title', '').lower()
                text = content + ' ' + title

                if any(kw in text for kw in keywords):
                    count += 1
                    if len(examples) < 3:
                        examples.append({
                            'text': (content or title)[:200],
                            'source': 'twitter' if 'tweet_id' in item or 'reply_id' in item else 'reddit'
                        })

            feature_results[feature] = {
                'count': count,
                'percentage': (count / total_positive * 100) if total_positive > 0 else 0,
                'examples': examples
            }

        return {
            'total_positive': total_positive,
            'features': feature_results
        }

    def get_summary(self) -> Dict:
        """Get complete summary of concerns and positive features"""
        concerns = self.analyze_concerns()
        features = self.analyze_positive_features()

        return {
            'concerns': concerns,
            'positive_features': features
        }


if __name__ == '__main__':
    analyzer = ConcernFeatureAnalyzer()

    print("=" * 80)
    print("우려사항 및 긍정 요인 분석")
    print("=" * 80)

    summary = analyzer.get_summary()

    # Concerns
    print(f"\n⚠️  우려사항 분석 (부정 의견 {summary['concerns']['total_negative']}개)")
    print("-" * 80)

    sorted_concerns = sorted(
        summary['concerns']['concerns'].items(),
        key=lambda x: x[1]['count'],
        reverse=True
    )

    for category, data in sorted_concerns:
        print(f"\n{category}: {data['count']}개 ({data['percentage']:.1f}%)")
        for i, ex in enumerate(data['examples'], 1):
            print(f"  {i}. [{ex['source']}] {ex['text'][:120]}...")

    # Positive Features
    print(f"\n\n✨ 긍정 요인 분석 (긍정 의견 {summary['positive_features']['total_positive']}개)")
    print("-" * 80)

    sorted_features = sorted(
        summary['positive_features']['features'].items(),
        key=lambda x: x[1]['count'],
        reverse=True
    )

    for feature, data in sorted_features:
        print(f"\n{feature}: {data['count']}개 ({data['percentage']:.1f}%)")
        for i, ex in enumerate(data['examples'], 1):
            print(f"  {i}. [{ex['source']}] {ex['text'][:120]}...")

    print("\n" + "=" * 80)
