#!/usr/bin/env python
"""
Filter Weibo posts and re-analyze only delivery robot related content
"""
import sys
from database import Database
from data_processor import DataProcessor
from sentiment_analyzer_chinese import ChineseSentimentAnalyzer


def main():
    """Filter and re-analyze Weibo posts"""
    print("=" * 70)
    print("Weibo Data Filtering and Re-analysis")
    print("=" * 70)

    db = Database()
    processor = DataProcessor(db)

    # Get all weibo posts
    all_posts = db.get_all_weibo_posts()
    total = len(all_posts)

    print(f"\nTotal Weibo posts in DB: {total}")

    # Filter using Chinese keywords
    print("\nFiltering using Chinese delivery robot keywords...")
    print("Relevant keywords: 配送机器人, 外卖机器人, 送餐机器人, 无人配送, 机器人配送, etc.")
    print("Excluding: 结婚, 离婚, 特斯拉, 股票, etc.\n")

    relevant_posts = []
    for post in all_posts:
        content = post.get('content', '')
        if processor.is_relevant_chinese(content):
            relevant_posts.append(post)

    relevant_count = len(relevant_posts)
    irrelevant_count = total - relevant_count

    print(f"Results:")
    print(f"  Relevant posts: {relevant_count} ({relevant_count/total*100:.1f}%)")
    print(f"  Irrelevant posts: {irrelevant_count} ({irrelevant_count/total*100:.1f}%)")

    # Show some irrelevant examples
    print(f"\n{'='*70}")
    print("Sample IRRELEVANT posts (first 5):")
    print(f"{'='*70}")
    irrelevant_posts = [p for p in all_posts if not processor.is_relevant_chinese(p.get('content', ''))]
    for i, post in enumerate(irrelevant_posts[:5], 1):
        content = post.get('content', '')[:100]
        keywords = post.get('keywords', '')
        print(f"\n{i}. Keyword: {keywords}")
        print(f"   Content: {content}...")

    # Show some relevant examples
    print(f"\n{'='*70}")
    print("Sample RELEVANT posts (first 5):")
    print(f"{'='*70}")
    for i, post in enumerate(relevant_posts[:5], 1):
        content = post.get('content', '')[:100]
        keywords = post.get('keywords', '')
        print(f"\n{i}. Keyword: {keywords}")
        print(f"   Content: {content}...")

    # Ask user to proceed
    print(f"\n{'='*70}")
    print("Next Steps:")
    print(f"{'='*70}")
    print("1. Delete existing sentiment_analysis records for Weibo")
    print(f"2. Analyze only {relevant_count} relevant posts")
    print("3. Save new results to database")

    response = input(f"\nProceed with filtering and re-analysis? (y/n): ")
    if response.lower() != 'y':
        print("Aborting.")
        sys.exit(0)

    # Delete existing weibo sentiment analysis
    print("\nDeleting existing Weibo sentiment records...")
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sentiment_analysis WHERE source_type = 'weibo'")
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    print(f"✓ Deleted {deleted} existing records")

    # Re-analyze only relevant posts
    print(f"\n{'='*70}")
    print(f"Analyzing {relevant_count} RELEVANT posts...")
    print(f"{'='*70}\n")

    analyzer = ChineseSentimentAnalyzer()
    saved = 0
    errors = 0

    for i, post in enumerate(relevant_posts):
        content = post.get('content', '')
        sentiment = analyzer.analyze_text(content)

        result = {
            'weibo_id': post.get('weibo_id'),
            'username': post.get('username'),
            'content': content,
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

        if analyzer.save_sentiment_to_db(result):
            saved += 1
        else:
            errors += 1

        # Progress
        if (i + 1) % 100 == 0:
            print(f"Progress: {i+1}/{relevant_count} ({(i+1)/relevant_count*100:.1f}%) - Saved: {saved}, Errors: {errors}")

    # Final results
    print(f"\n{'='*70}")
    print("FILTERING AND RE-ANALYSIS COMPLETE")
    print(f"{'='*70}")
    print(f"Total posts: {total}")
    print(f"Filtered as relevant: {relevant_count} ({relevant_count/total*100:.1f}%)")
    print(f"Filtered as irrelevant: {irrelevant_count} ({irrelevant_count/total*100:.1f}%)")
    print(f"Successfully analyzed: {saved}")
    print(f"Errors: {errors}")

    # Get sentiment breakdown
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sentiment, COUNT(*), ROUND(AVG(vader_score), 3)
        FROM sentiment_analysis
        WHERE source_type = 'weibo'
        GROUP BY sentiment
        ORDER BY COUNT(*) DESC
    """)
    results = cursor.fetchall()
    conn.close()

    print(f"\nSentiment Distribution (FILTERED DATA):")
    for sentiment, count, avg_score in results:
        pct = (count / saved * 100) if saved > 0 else 0
        print(f"  {sentiment.capitalize()}: {count:,} ({pct:.1f}%) - Avg Score: {avg_score}")

    print(f"\n✅ Filtered analysis complete!")
    print(f"{'='*70}")


if __name__ == '__main__':
    main()
