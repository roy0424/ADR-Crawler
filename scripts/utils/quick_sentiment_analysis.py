"""
Quick sentiment analysis for delivery robot data
Analyzes a sample of data for faster results
"""
from sentiment_analyzer import SentimentAnalyzer
import random


def quick_analysis(sample_size=20):
    """Run quick sentiment analysis on sample data"""
    analyzer = SentimentAnalyzer()

    print("=" * 70)
    print("Quick Sentiment Analysis (Sample-based)")
    print("=" * 70)

    # Analyze samples
    twitter_posts = analyzer.analyze_twitter_posts()
    reddit_posts = analyzer.analyze_reddit_posts()

    # Sample for quick display
    twitter_sample = random.sample(twitter_posts, min(sample_size, len(twitter_posts)))
    reddit_sample = random.sample(reddit_posts, min(sample_size, len(reddit_posts)))

    # Count sentiments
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

    twitter_stats = count_sentiments(twitter_posts)
    reddit_stats = count_sentiments(reddit_posts)

    print(f"\nTWITTER POSTS (Total: {twitter_stats['total']}):")
    print(f"  ✅ Positive: {twitter_stats['positive']} ({twitter_stats['positive_pct']:.1f}%)")
    print(f"  ❌ Negative: {twitter_stats['negative']} ({twitter_stats['negative_pct']:.1f}%)")
    print(f"  ⚪ Neutral:  {twitter_stats['neutral']} ({twitter_stats['neutral_pct']:.1f}%)")
    print(f"  📊 Avg VADER: {twitter_stats['avg_vader_score']:.3f}")

    print(f"\nREDDIT POSTS (Total: {reddit_stats['total']}):")
    print(f"  ✅ Positive: {reddit_stats['positive']} ({reddit_stats['positive_pct']:.1f}%)")
    print(f"  ❌ Negative: {reddit_stats['negative']} ({reddit_stats['negative_pct']:.1f}%)")
    print(f"  ⚪ Neutral:  {reddit_stats['neutral']} ({reddit_stats['neutral_pct']:.1f}%)")
    print(f"  📊 Avg VADER: {reddit_stats['avg_vader_score']:.3f}")

    # Overall sentiment
    all_items = twitter_posts + reddit_posts
    overall = count_sentiments(all_items)

    print(f"\nOVERALL SENTIMENT (Total: {overall['total']}):")
    print(f"  ✅ Positive: {overall['positive']} ({overall['positive_pct']:.1f}%)")
    print(f"  ❌ Negative: {overall['negative']} ({overall['negative_pct']:.1f}%)")
    print(f"  ⚪ Neutral:  {overall['neutral']} ({overall['neutral_pct']:.1f}%)")
    print(f"  📊 Avg VADER: {overall['avg_vader_score']:.3f}")

    print("\n" + "=" * 70)
    print("Top Positive Twitter Posts:")
    print("-" * 70)
    positive_twitter = [p for p in twitter_posts if p['sentiment'] == 'positive']
    positive_twitter.sort(key=lambda x: x.get('vader_score', 0), reverse=True)
    for post in positive_twitter[:3]:
        print(f"\n📱 @{post['username']} (👍 {post['likes']}, 🔄 {post['retweets']})")
        print(f"   {post['content'][:150]}...")
        print(f"   Sentiment: {post['sentiment'].upper()} (VADER: {post['vader_score']:.3f})")

    print("\n" + "=" * 70)
    print("Top Negative Twitter Posts:")
    print("-" * 70)
    negative_twitter = [p for p in twitter_posts if p['sentiment'] == 'negative']
    negative_twitter.sort(key=lambda x: x.get('vader_score', 0))
    for post in negative_twitter[:3]:
        print(f"\n📱 @{post['username']} (👍 {post['likes']}, 🔄 {post['retweets']})")
        print(f"   {post['content'][:150]}...")
        print(f"   Sentiment: {post['sentiment'].upper()} (VADER: {post['vader_score']:.3f})")

    print("\n" + "=" * 70)
    print("Top Positive Reddit Posts:")
    print("-" * 70)
    positive_reddit = [p for p in reddit_posts if p['sentiment'] == 'positive']
    positive_reddit.sort(key=lambda x: x.get('vader_score', 0), reverse=True)
    for post in positive_reddit[:3]:
        print(f"\n💬 r/{post['subreddit']} (⬆️ {post['score']}, 💬 {post['num_comments']})")
        print(f"   Title: {post['title']}")
        if post['content']:
            print(f"   {post['content'][:100]}...")
        print(f"   Sentiment: {post['sentiment'].upper()} (VADER: {post['vader_score']:.3f})")

    print("\n" + "=" * 70)
    print("Top Negative Reddit Posts:")
    print("-" * 70)
    negative_reddit = [p for p in reddit_posts if p['sentiment'] == 'negative']
    negative_reddit.sort(key=lambda x: x.get('vader_score', 0))
    for post in negative_reddit[:3]:
        print(f"\n💬 r/{post['subreddit']} (⬆️ {post['score']}, 💬 {post['num_comments']})")
        print(f"   Title: {post['title']}")
        if post['content']:
            print(f"   {post['content'][:100]}...")
        print(f"   Sentiment: {post['sentiment'].upper()} (VADER: {post['vader_score']:.3f})")

    print("\n" + "=" * 70)


if __name__ == '__main__':
    quick_analysis()
