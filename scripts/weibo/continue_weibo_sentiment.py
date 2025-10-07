#!/usr/bin/env python
"""
Continue Weibo Sentiment Analysis
Skips already analyzed posts and continues from where it left off
"""
import sys
import time
from sentiment_analyzer_chinese import ChineseSentimentAnalyzer
from database import Database


def main():
    """Continue analyzing remaining Weibo posts"""
    print("=" * 70)
    print("Continue Weibo Sentiment Analysis")
    print("=" * 70)

    # Initialize
    print("\nInitializing...")
    analyzer = ChineseSentimentAnalyzer()
    db = Database()

    # Get all posts
    all_posts = analyzer.get_weibo_posts()
    total = len(all_posts)

    # Get already analyzed weibo IDs
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT source_id FROM sentiment_analysis WHERE source_type = 'weibo'")
    analyzed_ids = {row[0] for row in cursor.fetchall()}
    conn.close()

    # Filter to only unanalyzed posts
    remaining_posts = [p for p in all_posts if p.get('weibo_id') not in analyzed_ids]
    remaining = len(remaining_posts)
    completed = len(analyzed_ids)

    print(f"\nTotal posts: {total}")
    print(f"Already analyzed: {completed} ({completed/total*100:.1f}%)")
    print(f"Remaining: {remaining} ({remaining/total*100:.1f}%)")

    if remaining == 0:
        print("\n✅ All posts already analyzed!")
        return

    print(f"\n{'='*70}")
    print(f"Processing {remaining} remaining posts...")
    print(f"{'='*70}\n")

    # Process with progress updates
    saved = 0
    errors = 0
    start_time = time.time()

    for i, post in enumerate(remaining_posts):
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

        # Progress every 100 posts
        if (i + 1) % 100 == 0:
            elapsed = time.time() - start_time
            rate = (i + 1) / elapsed
            eta = (remaining - i - 1) / rate if rate > 0 else 0

            print(f"Progress: {i+1}/{remaining} ({(i+1)/remaining*100:.1f}%) - "
                  f"Rate: {rate:.1f} posts/sec - ETA: {eta/60:.1f} min - "
                  f"Saved: {saved}, Errors: {errors}")

    # Final summary
    elapsed = time.time() - start_time
    print(f"\n{'='*70}")
    print("COMPLETE!")
    print(f"{'='*70}")
    print(f"Time: {elapsed/60:.1f} minutes")
    print(f"Processed: {remaining}")
    print(f"Saved: {saved}")
    print(f"Errors: {errors}")

    # Get final stats
    conn = db.get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM sentiment_analysis WHERE source_type = 'weibo'")
    final_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT sentiment, COUNT(*)
        FROM sentiment_analysis
        WHERE source_type = 'weibo'
        GROUP BY sentiment
    """)
    results = cursor.fetchall()
    conn.close()

    print(f"\nTotal in database: {final_count}")
    print(f"\nSentiment Distribution:")
    for sentiment, count in results:
        pct = (count / final_count * 100) if final_count > 0 else 0
        print(f"  {sentiment.capitalize()}: {count:,} ({pct:.1f}%)")

    print("\n✅ Analysis complete and saved to database!")
    print("=" * 70)


if __name__ == '__main__':
    # Run with unbuffered output
    sys.stdout.flush()
    main()
