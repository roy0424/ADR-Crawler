"""
Quick summary script for delivery robot sentiment analysis
Shows key metrics at a glance
"""
from generate_report import ReportGenerator


def print_summary():
    """Print a concise summary of the analysis"""
    generator = ReportGenerator()

    # Get sentiment summary
    sentiment_summary = generator.analyzer.get_sentiment_summary()

    print("\n" + "=" * 70)
    print(" " * 15 + "🤖 DELIVERY ROBOT SENTIMENT SUMMARY 🤖")
    print("=" * 70)

    # Calculate overall
    all_items = []
    for key in ['twitter_posts', 'twitter_replies', 'reddit_posts', 'reddit_comments']:
        stats = sentiment_summary[key]
        all_items.extend([
            {'sentiment': 'positive'} for _ in range(stats['positive'])
        ])
        all_items.extend([
            {'sentiment': 'negative'} for _ in range(stats['negative'])
        ])
        all_items.extend([
            {'sentiment': 'neutral'} for _ in range(stats['neutral'])
        ])

    overall_total = len(all_items)
    overall_positive = sum(1 for x in all_items if x['sentiment'] == 'positive')
    overall_negative = sum(1 for x in all_items if x['sentiment'] == 'negative')
    overall_neutral = sum(1 for x in all_items if x['sentiment'] == 'neutral')

    # Overall sentiment
    print(f"\n📊 OVERALL: {overall_total} items analyzed")
    print("-" * 70)

    # Visualization bar
    pos_bar = int(overall_positive / overall_total * 50)
    neg_bar = int(overall_negative / overall_total * 50)
    neu_bar = 50 - pos_bar - neg_bar

    print("  " + "🟢" * pos_bar + "🔴" * neg_bar + "⚪" * neu_bar)
    print(f"  ✅ Positive: {overall_positive:4d} ({overall_positive/overall_total*100:5.1f}%)")
    print(f"  ❌ Negative: {overall_negative:4d} ({overall_negative/overall_total*100:5.1f}%)")
    print(f"  ⚪ Neutral:  {overall_neutral:4d} ({overall_neutral/overall_total*100:5.1f}%)")
    print(f"  📊 Ratio:    {overall_positive}:{overall_negative} = {overall_positive/overall_negative:.1f}:1")

    # Platform breakdown
    print(f"\n📱 BY PLATFORM:")
    print("-" * 70)

    # Twitter
    tw_posts = sentiment_summary['twitter_posts']
    tw_replies = sentiment_summary['twitter_replies']
    tw_total = tw_posts['total'] + tw_replies['total']
    tw_positive = tw_posts['positive'] + tw_replies['positive']
    tw_negative = tw_posts['negative'] + tw_replies['negative']

    print(f"  Twitter ({tw_total} items):")
    print(f"    Posts:   {tw_posts['positive']:3d}✅ {tw_posts['negative']:3d}❌ {tw_posts['neutral']:3d}⚪ "
          f"(VADER: {tw_posts['avg_vader_score']:+.3f})")
    print(f"    Replies: {tw_replies['positive']:3d}✅ {tw_replies['negative']:3d}❌ {tw_replies['neutral']:3d}⚪ "
          f"(VADER: {tw_replies['avg_vader_score']:+.3f})")

    # Reddit
    rd_posts = sentiment_summary['reddit_posts']
    rd_comments = sentiment_summary['reddit_comments']
    rd_total = rd_posts['total'] + rd_comments['total']
    rd_positive = rd_posts['positive'] + rd_comments['positive']
    rd_negative = rd_posts['negative'] + rd_comments['negative']

    print(f"\n  Reddit ({rd_total} items):")
    print(f"    Posts:    {rd_posts['positive']:3d}✅ {rd_posts['negative']:3d}❌ {rd_posts['neutral']:3d}⚪ "
          f"(VADER: {rd_posts['avg_vader_score']:+.3f})")
    print(f"    Comments: {rd_comments['positive']:3d}✅ {rd_comments['negative']:3d}❌ {rd_comments['neutral']:3d}⚪ "
          f"(VADER: {rd_comments['avg_vader_score']:+.3f})")

    # Key findings
    print(f"\n💡 KEY FINDINGS:")
    print("-" * 70)

    # Most positive platform
    if rd_posts['avg_vader_score'] > tw_posts['avg_vader_score']:
        print(f"  • Reddit posts are more positive than Twitter posts")
        print(f"    (VADER: {rd_posts['avg_vader_score']:.3f} vs {tw_posts['avg_vader_score']:.3f})")
    else:
        print(f"  • Twitter posts are more positive than Reddit posts")
        print(f"    (VADER: {tw_posts['avg_vader_score']:.3f} vs {rd_posts['avg_vader_score']:.3f})")

    # Comments vs Posts
    posts_positive_pct = (tw_posts['positive'] + rd_posts['positive']) / (tw_posts['total'] + rd_posts['total']) * 100
    comments_positive_pct = (tw_replies['positive'] + rd_comments['positive']) / (tw_replies['total'] + rd_comments['total']) * 100

    if posts_positive_pct > comments_positive_pct:
        print(f"  • Posts are more positive than comments/replies")
        print(f"    (Posts: {posts_positive_pct:.1f}% vs Comments: {comments_positive_pct:.1f}%)")
    else:
        print(f"  • Comments/replies are more positive than posts")
        print(f"    (Comments: {comments_positive_pct:.1f}% vs Posts: {posts_positive_pct:.1f}%)")

    # Overall verdict
    if overall_positive / overall_total > 0.5:
        print(f"\n  🎉 VERDICT: Overall sentiment is POSITIVE!")
    elif overall_negative / overall_total > 0.5:
        print(f"\n  ⚠️  VERDICT: Overall sentiment is NEGATIVE")
    else:
        print(f"\n  ⚖️  VERDICT: Overall sentiment is MIXED")

    print("\n" + "=" * 70)
    print("Run 'python generate_report.py' for detailed analysis")
    print("=" * 70 + "\n")


if __name__ == '__main__':
    print_summary()
