#!/usr/bin/env python
"""
Weibo Sentiment Analysis Script
Analyzes Chinese Weibo posts about delivery robots and exports results to Excel
"""
import sys
import argparse
from datetime import datetime
from sentiment_analyzer_chinese import ChineseSentimentAnalyzer
from database import Database


def print_summary(summary: dict):
    """Print sentiment analysis summary"""
    print("\n" + "=" * 70)
    print("Weibo Sentiment Analysis Summary")
    print("=" * 70)
    print(f"\nTotal posts analyzed: {summary['total']}")
    print(f"Analysis method: {summary['method']}")
    print(f"\nSentiment Distribution:")
    print(f"  Positive: {summary['positive']:,} ({summary['positive_pct']:.1f}%)")
    print(f"  Negative: {summary['negative']:,} ({summary['negative_pct']:.1f}%)")
    print(f"  Neutral:  {summary['neutral']:,} ({summary['neutral_pct']:.1f}%)")
    print(f"\nAverage Scores:")
    print(f"  Sentiment score: {summary['avg_score']:.3f} (0=negative, 1=positive)")
    print(f"  Confidence: {summary['avg_confidence']:.3f}")
    print("=" * 70)


def print_top_posts(analyzer: ChineseSentimentAnalyzer, sentiment_type: str, limit: int = 5):
    """Print top posts by sentiment and engagement"""
    print(f"\n\nTop {limit} {sentiment_type.upper()} Posts (by engagement)")
    print("-" * 70)

    posts = analyzer.get_top_posts_by_sentiment(sentiment_type, limit=limit)

    if not posts:
        print(f"No {sentiment_type} posts found.")
        return

    for i, post in enumerate(posts, 1):
        print(f"\n{i}. [{post['username']}]")
        print(f"   Search Term: {post['keywords']}")
        content = post['content'][:100] + "..." if len(post['content']) > 100 else post['content']
        print(f"   Content: {content}")
        print(f"   Sentiment: {post['sentiment'].upper()} (score: {post['score']:.2f}, confidence: {post['confidence']:.2f})")
        print(f"   Engagement: {post['likes']:,} likes, {post['reposts']:,} reposts, {post['comments']:,} comments")
        if post['posted_date']:
            print(f"   Posted: {post['posted_date']}")


def export_to_excel(analyzer: ChineseSentimentAnalyzer, output_file: str = None):
    """Export analysis results to Excel"""
    try:
        import pandas as pd
    except ImportError:
        print("\n⚠️  pandas not installed. Cannot export to Excel.")
        print("Install with: pip install pandas openpyxl")
        return False

    if not output_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f'weibo_sentiment_analysis_{timestamp}.xlsx'

    print(f"\n📊 Exporting results to {output_file}...")

    results = analyzer.analyze_weibo_posts()

    # Create DataFrame
    df = pd.DataFrame(results)

    # Reorder columns
    column_order = [
        'weibo_id', 'username', 'content', 'cleaned_content',
        'sentiment', 'score', 'confidence', 'method',
        'likes', 'reposts', 'comments',
        'keywords', 'posted_date'
    ]
    df = df[[col for col in column_order if col in df.columns]]

    # Create Excel writer
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        # Write main results
        df.to_excel(writer, sheet_name='Weibo Analysis', index=False)

        # Create summary sheet
        summary = analyzer.get_sentiment_summary()
        summary_data = {
            'Metric': [
                'Total Posts',
                'Positive Count',
                'Negative Count',
                'Neutral Count',
                'Positive %',
                'Negative %',
                'Neutral %',
                'Avg Score',
                'Avg Confidence',
                'Method'
            ],
            'Value': [
                summary['total'],
                summary['positive'],
                summary['negative'],
                summary['neutral'],
                f"{summary['positive_pct']:.2f}%",
                f"{summary['negative_pct']:.2f}%",
                f"{summary['neutral_pct']:.2f}%",
                f"{summary['avg_score']:.3f}",
                f"{summary['avg_confidence']:.3f}",
                summary['method']
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)

        # Top positive posts
        top_positive = analyzer.get_top_posts_by_sentiment('positive', limit=20)
        if top_positive:
            top_pos_df = pd.DataFrame(top_positive)
            top_pos_df = top_pos_df[[col for col in column_order if col in top_pos_df.columns]]
            top_pos_df.to_excel(writer, sheet_name='Top Positive', index=False)

        # Top negative posts
        top_negative = analyzer.get_top_posts_by_sentiment('negative', limit=20)
        if top_negative:
            top_neg_df = pd.DataFrame(top_negative)
            top_neg_df = top_neg_df[[col for col in column_order if col in top_neg_df.columns]]
            top_neg_df.to_excel(writer, sheet_name='Top Negative', index=False)

        # Keyword breakdown
        keyword_stats = {}
        for post in results:
            keyword = post.get('keywords', 'Unknown')
            sentiment = post.get('sentiment', 'neutral')

            if keyword not in keyword_stats:
                keyword_stats[keyword] = {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0}

            keyword_stats[keyword][sentiment] += 1
            keyword_stats[keyword]['total'] += 1

        keyword_data = []
        for keyword, stats in keyword_stats.items():
            keyword_data.append({
                'Keyword': keyword,
                'Total': stats['total'],
                'Positive': stats['positive'],
                'Negative': stats['negative'],
                'Neutral': stats['neutral'],
                'Positive %': f"{(stats['positive'] / stats['total'] * 100):.1f}%" if stats['total'] > 0 else "0%",
                'Negative %': f"{(stats['negative'] / stats['total'] * 100):.1f}%" if stats['total'] > 0 else "0%"
            })

        keyword_df = pd.DataFrame(keyword_data)
        keyword_df = keyword_df.sort_values('Total', ascending=False)
        keyword_df.to_excel(writer, sheet_name='By Keyword', index=False)

    print(f"✅ Successfully exported to {output_file}")
    return True


def compare_with_english_market(analyzer: ChineseSentimentAnalyzer):
    """Compare Chinese (Weibo) sentiment with English market (Twitter/Reddit)"""
    print("\n\n" + "=" * 70)
    print("Comparison: Chinese Market (Weibo) vs English Market (Twitter/Reddit)")
    print("=" * 70)

    # Get Weibo summary
    weibo_summary = analyzer.get_sentiment_summary()

    # Get English market data (if available)
    db = Database()

    try:
        from sentiment_analyzer import SentimentAnalyzer
        english_analyzer = SentimentAnalyzer()

        if english_analyzer.vader_available or english_analyzer.textblob_available:
            english_summary = english_analyzer.get_sentiment_summary()

            print("\n📊 Weibo (China):")
            print(f"   Positive: {weibo_summary['positive_pct']:.1f}%")
            print(f"   Negative: {weibo_summary['negative_pct']:.1f}%")
            print(f"   Neutral: {weibo_summary['neutral_pct']:.1f}%")

            # Twitter
            if 'twitter_posts' in english_summary and english_summary['twitter_posts']['total'] > 0:
                twitter = english_summary['twitter_posts']
                print(f"\n📊 Twitter (Global):")
                print(f"   Positive: {twitter['positive_pct']:.1f}%")
                print(f"   Negative: {twitter['negative_pct']:.1f}%")
                print(f"   Neutral: {twitter['neutral_pct']:.1f}%")

            # Reddit
            if 'reddit_posts' in english_summary and english_summary['reddit_posts']['total'] > 0:
                reddit = english_summary['reddit_posts']
                print(f"\n📊 Reddit (Global):")
                print(f"   Positive: {reddit['positive_pct']:.1f}%")
                print(f"   Negative: {reddit['negative_pct']:.1f}%")
                print(f"   Neutral: {reddit['neutral_pct']:.1f}%")

            print("\n" + "=" * 70)
            print("Key Insights:")
            print("  - Chinese market sentiment may differ due to cultural context")
            print("  - Different platforms attract different audiences")
            print("  - Consider local delivery robot companies (Meituan, etc.)")
            print("=" * 70)
        else:
            print("\n⚠️  English sentiment analyzer not configured")
            print("Showing Weibo data only")

    except Exception as e:
        print(f"\n⚠️  Could not load English market data: {e}")
        print("Showing Weibo data only")


def main():
    """Main analysis function"""
    parser = argparse.ArgumentParser(
        description='Analyze sentiment of Weibo posts about delivery robots'
    )
    parser.add_argument(
        '--export',
        action='store_true',
        help='Export results to Excel file'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output Excel filename (default: auto-generated with timestamp)'
    )
    parser.add_argument(
        '--compare',
        action='store_true',
        help='Compare with English market (Twitter/Reddit)'
    )
    parser.add_argument(
        '--top',
        type=int,
        default=5,
        help='Number of top posts to display (default: 5)'
    )

    args = parser.parse_args()

    # Initialize analyzer
    print("Initializing Chinese sentiment analyzer...")
    analyzer = ChineseSentimentAnalyzer()

    if not analyzer.snownlp_available:
        print("\n⚠️  Warning: SnowNLP not installed!")
        print("Install with: pip install snownlp")
        print("Using rule-based fallback method (less accurate)\n")

    # Get and print summary
    summary = analyzer.get_sentiment_summary()
    print_summary(summary)

    # Print top posts
    print_top_posts(analyzer, 'positive', limit=args.top)
    print_top_posts(analyzer, 'negative', limit=args.top)

    # Export to Excel if requested
    if args.export:
        export_to_excel(analyzer, args.output)

    # Compare markets if requested
    if args.compare:
        compare_with_english_market(analyzer)

    print("\n✅ Analysis complete!")


if __name__ == '__main__':
    main()
