#!/usr/bin/env python
"""
Save Weibo Sentiment Analysis to Database (Batch Processing)
Processes posts in batches for better progress tracking
"""
import sys
import time
from sentiment_analyzer_chinese import ChineseSentimentAnalyzer
from database import Database


def analyze_and_save_batch(analyzer, posts, start_idx, batch_size):
    """Analyze and save a batch of posts"""
    end_idx = min(start_idx + batch_size, len(posts))
    batch = posts[start_idx:end_idx]

    saved = 0
    errors = 0

    for post in batch:
        content = post.get('content', '')
        sentiment = analyzer.analyze_text(content)

        result = {
            'weibo_id': post.get('weibo_id'),
            'username': post.get('username'),
            'content': content,
            'cleaned_content': analyzer.clean_chinese_text(content),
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

    return saved, errors


def main():
    """Analyze Weibo posts in batches and save to database"""
    print("=" * 70)
    print("Weibo Sentiment Analysis - Batch Processing")
    print("=" * 70)

    # Initialize
    analyzer = ChineseSentimentAnalyzer()

    if not analyzer.snownlp_available:
        print("\n⚠️  SnowNLP not available, using rule-based method")
    else:
        print("\n✅ SnowNLP loaded successfully")

    # Get posts
    posts = analyzer.get_weibo_posts()
    total = len(posts)

    print(f"\nTotal posts to analyze: {total}")

    # Check existing
    db = Database()
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM sentiment_analysis WHERE source_type = 'weibo'")
    existing = cursor.fetchone()[0]
    conn.close()

    print(f"Existing records in DB: {existing}")

    # Batch settings
    batch_size = 100
    total_batches = (total + batch_size - 1) // batch_size

    print(f"\nProcessing in batches of {batch_size}")
    print(f"Total batches: {total_batches}")
    print("=" * 70 + "\n")

    # Process batches
    total_saved = 0
    total_errors = 0
    start_time = time.time()

    for batch_num in range(total_batches):
        start_idx = batch_num * batch_size
        end_idx = min(start_idx + batch_size, total)

        batch_start = time.time()
        saved, errors = analyze_and_save_batch(analyzer, posts, start_idx, batch_size)
        batch_time = time.time() - batch_start

        total_saved += saved
        total_errors += errors

        # Progress
        progress = (batch_num + 1) / total_batches * 100
        elapsed = time.time() - start_time
        eta = (elapsed / (batch_num + 1)) * (total_batches - batch_num - 1)

        print(f"Batch {batch_num + 1}/{total_batches} ({start_idx + 1}-{end_idx}/{total}): "
              f"{saved} saved, {errors} errors, {batch_time:.1f}s - "
              f"Progress: {progress:.1f}%, ETA: {eta/60:.1f}m")

        # Commit checkpoint every 10 batches
        if (batch_num + 1) % 10 == 0:
            print(f"  ✓ Checkpoint: {total_saved} total saved so far")

    # Final summary
    elapsed = time.time() - start_time
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print(f"\nTotal time: {elapsed/60:.1f} minutes")
    print(f"Posts analyzed: {total}")
    print(f"Successfully saved: {total_saved}")
    print(f"Errors: {total_errors}")

    # Get sentiment breakdown
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sentiment, COUNT(*)
        FROM sentiment_analysis
        WHERE source_type = 'weibo'
        GROUP BY sentiment
    """)
    results = cursor.fetchall()
    conn.close()

    print(f"\nSentiment Distribution:")
    sentiment_counts = dict(results)
    for sentiment in ['positive', 'negative', 'neutral']:
        count = sentiment_counts.get(sentiment, 0)
        pct = (count / total * 100) if total > 0 else 0
        print(f"  {sentiment.capitalize()}: {count:,} ({pct:.1f}%)")

    print("\n✅ All results saved to database!")
    print("=" * 70)


if __name__ == '__main__':
    main()
