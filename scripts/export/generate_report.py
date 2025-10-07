"""
Comprehensive analysis report generator for delivery robot data
Generates detailed statistics and insights
"""
from datetime import datetime
from typing import Dict
import json
from sentiment_analyzer import SentimentAnalyzer
from keyword_extractor import KeywordExtractor
from database import Database
from data_processor import DataProcessor
from concern_feature_analyzer import ConcernFeatureAnalyzer


class ReportGenerator:
    """Generate comprehensive analysis reports"""

    def __init__(self):
        self.analyzer = SentimentAnalyzer()
        self.extractor = KeywordExtractor()
        self.db = Database()
        self.processor = DataProcessor()
        self.concern_analyzer = ConcernFeatureAnalyzer()

    def generate_full_report(self, save_to_db: bool = True) -> Dict:
        """Generate complete analysis report"""

        print("\n" + "=" * 80)
        print(" " * 20 + "DELIVERY ROBOT SENTIMENT ANALYSIS REPORT")
        print(" " * 30 + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        print("=" * 80)

        # 1. Data Overview
        print("\n📊 DATA OVERVIEW")
        print("-" * 80)

        filter_stats = self.processor.get_stats()
        print(f"Twitter Posts:    {filter_stats['twitter_posts']['total']:4d} total, "
              f"{filter_stats['twitter_posts']['filtered']:4d} relevant ({filter_stats['twitter_posts']['percentage']:.1f}%)")
        print(f"Twitter Replies:  {filter_stats['twitter_replies']['total']:4d} total, "
              f"{filter_stats['twitter_replies']['filtered']:4d} relevant ({filter_stats['twitter_replies']['percentage']:.1f}%)")
        print(f"Reddit Posts:     {filter_stats['reddit_posts']['total']:4d} total, "
              f"{filter_stats['reddit_posts']['filtered']:4d} relevant ({filter_stats['reddit_posts']['percentage']:.1f}%)")
        print(f"Reddit Comments:  {filter_stats['reddit_comments']['total']:4d} total, "
              f"{filter_stats['reddit_comments']['filtered']:4d} relevant ({filter_stats['reddit_comments']['percentage']:.1f}%)")

        # 2. Sentiment Analysis
        print("\n\n😊 SENTIMENT ANALYSIS")
        print("-" * 80)

        sentiment_summary = self.analyzer.get_sentiment_summary()

        # Overall sentiment (including comments/replies)
        twitter_posts_analysis = self.analyzer.analyze_twitter_posts()
        reddit_posts_analysis = self.analyzer.analyze_reddit_posts()
        twitter_replies_analysis = self.analyzer.analyze_twitter_replies()
        reddit_comments_analysis = self.analyzer.analyze_reddit_comments()

        all_items = (twitter_posts_analysis + reddit_posts_analysis +
                    twitter_replies_analysis + reddit_comments_analysis)

        overall_positive = sum(1 for p in all_items if p['sentiment'] == 'positive')
        overall_negative = sum(1 for p in all_items if p['sentiment'] == 'negative')
        overall_neutral = sum(1 for p in all_items if p['sentiment'] == 'neutral')
        overall_total = len(all_items)

        print(f"\nOVERALL ({overall_total} items analyzed - posts + comments/replies):")
        print(f"  ✅ Positive: {overall_positive:3d} ({overall_positive/overall_total*100:.1f}%)")
        print(f"  ❌ Negative: {overall_negative:3d} ({overall_negative/overall_total*100:.1f}%)")
        print(f"  ⚪ Neutral:  {overall_neutral:3d} ({overall_neutral/overall_total*100:.1f}%)")

        print(f"\nTWITTER POSTS ({sentiment_summary['twitter_posts']['total']} posts):")
        print(f"  ✅ Positive: {sentiment_summary['twitter_posts']['positive']:3d} "
              f"({sentiment_summary['twitter_posts']['positive_pct']:.1f}%)")
        print(f"  ❌ Negative: {sentiment_summary['twitter_posts']['negative']:3d} "
              f"({sentiment_summary['twitter_posts']['negative_pct']:.1f}%)")
        print(f"  ⚪ Neutral:  {sentiment_summary['twitter_posts']['neutral']:3d} "
              f"({sentiment_summary['twitter_posts']['neutral_pct']:.1f}%)")
        print(f"  📊 Avg VADER: {sentiment_summary['twitter_posts']['avg_vader_score']:.3f}")

        print(f"\nTWITTER REPLIES ({sentiment_summary['twitter_replies']['total']} replies):")
        print(f"  ✅ Positive: {sentiment_summary['twitter_replies']['positive']:3d} "
              f"({sentiment_summary['twitter_replies']['positive_pct']:.1f}%)")
        print(f"  ❌ Negative: {sentiment_summary['twitter_replies']['negative']:3d} "
              f"({sentiment_summary['twitter_replies']['negative_pct']:.1f}%)")
        print(f"  ⚪ Neutral:  {sentiment_summary['twitter_replies']['neutral']:3d} "
              f"({sentiment_summary['twitter_replies']['neutral_pct']:.1f}%)")
        print(f"  📊 Avg VADER: {sentiment_summary['twitter_replies']['avg_vader_score']:.3f}")

        print(f"\nREDDIT POSTS ({sentiment_summary['reddit_posts']['total']} posts):")
        print(f"  ✅ Positive: {sentiment_summary['reddit_posts']['positive']:3d} "
              f"({sentiment_summary['reddit_posts']['positive_pct']:.1f}%)")
        print(f"  ❌ Negative: {sentiment_summary['reddit_posts']['negative']:3d} "
              f"({sentiment_summary['reddit_posts']['negative_pct']:.1f}%)")
        print(f"  ⚪ Neutral:  {sentiment_summary['reddit_posts']['neutral']:3d} "
              f"({sentiment_summary['reddit_posts']['neutral_pct']:.1f}%)")
        print(f"  📊 Avg VADER: {sentiment_summary['reddit_posts']['avg_vader_score']:.3f}")

        print(f"\nREDDIT COMMENTS ({sentiment_summary['reddit_comments']['total']} comments):")
        print(f"  ✅ Positive: {sentiment_summary['reddit_comments']['positive']:3d} "
              f"({sentiment_summary['reddit_comments']['positive_pct']:.1f}%)")
        print(f"  ❌ Negative: {sentiment_summary['reddit_comments']['negative']:3d} "
              f"({sentiment_summary['reddit_comments']['negative_pct']:.1f}%)")
        print(f"  ⚪ Neutral:  {sentiment_summary['reddit_comments']['neutral']:3d} "
              f"({sentiment_summary['reddit_comments']['neutral_pct']:.1f}%)")
        print(f"  📊 Avg VADER: {sentiment_summary['reddit_comments']['avg_vader_score']:.3f}")

        # 3. Keyword Analysis
        print("\n\n🔑 KEYWORD ANALYSIS")
        print("-" * 80)

        twitter_keywords = self.extractor.analyze_twitter_posts()
        reddit_keywords = self.extractor.analyze_reddit_posts()

        print("\nTop Keywords - Twitter:")
        for i, (keyword, count) in enumerate(twitter_keywords['top_keywords'][:10], 1):
            print(f"  {i:2d}. {keyword:20s} ({count:3d})")

        print("\nTop Keywords - Reddit:")
        for i, (keyword, count) in enumerate(reddit_keywords['top_keywords'][:10], 1):
            print(f"  {i:2d}. {keyword:20s} ({count:3d})")

        # 4. Topic Distribution
        print("\n\n📌 TOPIC DISTRIBUTION")
        print("-" * 80)

        topic_sentiments = self.extractor.get_sentiment_by_topic()
        sorted_topics = sorted(topic_sentiments.items(), key=lambda x: x[1]['total'], reverse=True)

        for topic, stats in sorted_topics:
            if stats['total'] > 0:
                print(f"\n{topic.upper()} ({stats['total']} mentions):")
                print(f"  ✅ {stats['positive']:3d} ({stats['positive_pct']:.1f}%)  "
                      f"❌ {stats['negative']:3d} ({stats['negative_pct']:.1f}%)  "
                      f"⚪ {stats['neutral']:3d} ({stats['neutral_pct']:.1f}%)")

        # 5. Key Insights
        print("\n\n💡 KEY INSIGHTS")
        print("-" * 80)

        # Find most positive topic
        most_positive_topic = max(
            [(t, s) for t, s in topic_sentiments.items() if s['total'] > 10],
            key=lambda x: x[1]['positive_pct']
        )
        print(f"\n✅ Most Positive Topic: {most_positive_topic[0].upper()}")
        print(f"   {most_positive_topic[1]['positive_pct']:.1f}% positive "
              f"({most_positive_topic[1]['positive']}/{most_positive_topic[1]['total']} posts)")

        # Find most negative topic
        most_negative_topic = max(
            [(t, s) for t, s in topic_sentiments.items() if s['total'] > 10],
            key=lambda x: x[1]['negative_pct']
        )
        print(f"\n❌ Most Concerning Topic: {most_negative_topic[0].upper()}")
        print(f"   {most_negative_topic[1]['negative_pct']:.1f}% negative "
              f"({most_negative_topic[1]['negative']}/{most_negative_topic[1]['total']} posts)")

        # Platform comparison
        twitter_avg = sentiment_summary['twitter_posts']['avg_vader_score']
        reddit_avg = sentiment_summary['reddit_posts']['avg_vader_score']

        print(f"\n📱 Platform Comparison:")
        if reddit_avg > twitter_avg:
            diff = (reddit_avg - twitter_avg) * 100
            print(f"   Reddit is more positive than Twitter (VADER diff: +{diff:.1f}%)")
        else:
            diff = (twitter_avg - reddit_avg) * 100
            print(f"   Twitter is more positive than Reddit (VADER diff: +{diff:.1f}%)")

        # Sentiment ratio
        positive_ratio = overall_positive / overall_total * 100
        negative_ratio = overall_negative / overall_total * 100

        print(f"\n📈 Sentiment Ratio:")
        print(f"   Positive-to-Negative Ratio: {overall_positive}:{overall_negative} "
              f"({positive_ratio/negative_ratio:.1f}:1)")

        if positive_ratio > 50:
            print(f"   ✅ Overall sentiment is POSITIVE ({positive_ratio:.1f}%)")
        elif negative_ratio > 50:
            print(f"   ❌ Overall sentiment is NEGATIVE ({negative_ratio:.1f}%)")
        else:
            print(f"   ⚪ Overall sentiment is MIXED")

        # 6. Concerns and Positive Features
        print("\n\n⚠️ SPECIFIC CONCERNS ANALYSIS")
        print("-" * 80)

        concern_summary = self.concern_analyzer.get_summary()
        concerns = concern_summary['concerns']

        print(f"\n부정 의견 {concerns['total_negative']}개 분석:")
        sorted_concerns = sorted(
            concerns['concerns'].items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )

        for category, data in sorted_concerns:
            if data['count'] > 0:
                print(f"\n{category}: {data['count']}개 ({data['percentage']:.1f}%)")
                if data['examples']:
                    print(f"  예시: {data['examples'][0]['text'][:100]}...")

        print("\n\n✨ POSITIVE FEATURES ANALYSIS")
        print("-" * 80)

        features = concern_summary['positive_features']

        print(f"\n긍정 의견 {features['total_positive']}개 분석:")
        sorted_features = sorted(
            features['features'].items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )

        for feature, data in sorted_features:
            if data['count'] > 0:
                print(f"\n{feature}: {data['count']}개 ({data['percentage']:.1f}%)")
                if data['examples']:
                    print(f"  예시: {data['examples'][0]['text'][:100]}...")

        # 7. Save to database if requested
        if save_to_db:
            print("\n\n💾 SAVING TO DATABASE")
            print("-" * 80)

            # Save Twitter summary
            twitter_summary = {
                'report_date': datetime.now().date().isoformat(),
                'platform': 'twitter',
                'total_posts': sentiment_summary['twitter_posts']['total'],
                'positive_count': sentiment_summary['twitter_posts']['positive'],
                'negative_count': sentiment_summary['twitter_posts']['negative'],
                'neutral_count': sentiment_summary['twitter_posts']['neutral'],
                'positive_pct': sentiment_summary['twitter_posts']['positive_pct'],
                'negative_pct': sentiment_summary['twitter_posts']['negative_pct'],
                'neutral_pct': sentiment_summary['twitter_posts']['neutral_pct'],
                'avg_vader_score': sentiment_summary['twitter_posts']['avg_vader_score'],
                'top_keywords': json.dumps(twitter_keywords['top_keywords'][:10]),
                'top_topics': json.dumps(twitter_keywords['topic_distribution'])
            }
            self.db.insert_statistics_summary(twitter_summary)

            # Save Reddit summary
            reddit_summary = {
                'report_date': datetime.now().date().isoformat(),
                'platform': 'reddit',
                'total_posts': sentiment_summary['reddit_posts']['total'],
                'positive_count': sentiment_summary['reddit_posts']['positive'],
                'negative_count': sentiment_summary['reddit_posts']['negative'],
                'neutral_count': sentiment_summary['reddit_posts']['neutral'],
                'positive_pct': sentiment_summary['reddit_posts']['positive_pct'],
                'negative_pct': sentiment_summary['reddit_posts']['negative_pct'],
                'neutral_pct': sentiment_summary['reddit_posts']['neutral_pct'],
                'avg_vader_score': sentiment_summary['reddit_posts']['avg_vader_score'],
                'top_keywords': json.dumps(reddit_keywords['top_keywords'][:10]),
                'top_topics': json.dumps(reddit_keywords['topic_distribution'])
            }
            self.db.insert_statistics_summary(reddit_summary)

            # Save individual sentiment analyses
            print("Saving Twitter posts sentiment analyses...")
            for post in twitter_posts_analysis:
                self.db.insert_sentiment_analysis({
                    'source_type': 'twitter_post',
                    'source_id': post['tweet_id'],
                    'content_preview': post['content'][:200],
                    'sentiment': post['sentiment'],
                    'vader_score': post.get('vader_score', 0.0),
                    'textblob_score': post.get('textblob_score', 0.0),
                    'confidence': post['confidence'],
                    'method': post['method']
                })

            print("Saving Twitter replies sentiment analyses...")
            for reply in twitter_replies_analysis:
                self.db.insert_sentiment_analysis({
                    'source_type': 'twitter_reply',
                    'source_id': reply['reply_id'],
                    'content_preview': reply['content'][:200],
                    'sentiment': reply['sentiment'],
                    'vader_score': reply.get('vader_score', 0.0),
                    'textblob_score': 0.0,
                    'confidence': reply['confidence'],
                    'method': 'vader'
                })

            print("Saving Reddit posts sentiment analyses...")
            for post in reddit_posts_analysis:
                self.db.insert_sentiment_analysis({
                    'source_type': 'reddit_post',
                    'source_id': post['post_id'],
                    'content_preview': post['title'][:200],
                    'sentiment': post['sentiment'],
                    'vader_score': post.get('vader_score', 0.0),
                    'textblob_score': post.get('textblob_score', 0.0),
                    'confidence': post['confidence'],
                    'method': post['method']
                })

            print("Saving Reddit comments sentiment analyses...")
            for comment in reddit_comments_analysis:
                self.db.insert_sentiment_analysis({
                    'source_type': 'reddit_comment',
                    'source_id': comment['comment_id'],
                    'content_preview': comment['content'][:200],
                    'sentiment': comment['sentiment'],
                    'vader_score': comment.get('vader_score', 0.0),
                    'textblob_score': 0.0,
                    'confidence': comment['confidence'],
                    'method': 'vader'
                })

            print("✅ Report data saved to database")

        print("\n" + "=" * 80)
        print(" " * 30 + "END OF REPORT")
        print("=" * 80 + "\n")

        return {
            'overall_sentiment': {
                'total': overall_total,
                'positive': overall_positive,
                'negative': overall_negative,
                'neutral': overall_neutral,
                'positive_pct': positive_ratio,
                'negative_pct': negative_ratio
            },
            'twitter_posts': sentiment_summary['twitter_posts'],
            'twitter_replies': sentiment_summary['twitter_replies'],
            'reddit_posts': sentiment_summary['reddit_posts'],
            'reddit_comments': sentiment_summary['reddit_comments'],
            'topic_sentiments': topic_sentiments,
            'twitter_keywords': twitter_keywords,
            'reddit_keywords': reddit_keywords
        }


if __name__ == '__main__':
    generator = ReportGenerator()
    report = generator.generate_full_report(save_to_db=True)
