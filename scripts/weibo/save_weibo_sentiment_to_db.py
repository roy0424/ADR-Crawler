#!/usr/bin/env python
"""
Save Weibo Sentiment Analysis to Database
Analyzes all Weibo posts and saves results to sentiment_analysis table
"""
import sys
from sentiment_analyzer_chinese import ChineseSentimentAnalyzer
from database import Database


def main():
    """Analyze Weibo posts and save to database"""
    print("=" * 70)
    print("Weibo Sentiment Analysis - Database Save")
    print("=" * 70)

    # Initialize analyzer
    print("\nInitializing Chinese sentiment analyzer...")
    analyzer = ChineseSentimentAnalyzer()

    if not analyzer.snownlp_available:
        print("\n⚠️  Warning: SnowNLP not installed!")
        print("Install with: pip install snownlp")
        response = input("Continue with rule-based method? (y/n): ")
        if response.lower() != 'y':
            print("Aborting.")
            sys.exit(0)

    # Check current database state
    db = Database()
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM sentiment_analysis WHERE source_type = 'weibo'")
    existing_count = cursor.fetchone()[0]
    conn.close()

    print(f"\nCurrent database state:")
    print(f"  Existing Weibo sentiment records: {existing_count}")

    # Get total posts to analyze
    posts = analyzer.get_weibo_posts()
    total_posts = len(posts)
    print(f"  Total Weibo posts to analyze: {total_posts}")

    if existing_count > 0:
        print(f"\n⚠️  Note: {existing_count} Weibo sentiment records already exist.")
        print("The script will update existing records (INSERT OR REPLACE).")

    # Confirm before proceeding
    response = input(f"\nProceed with analyzing {total_posts} posts? (y/n): ")
    if response.lower() != 'y':
        print("Aborting.")
        sys.exit(0)

    print("\n" + "=" * 70)
    print("Starting analysis and database save...")
    print("This may take 5-10 minutes for ~6,000 posts")
    print("=" * 70 + "\n")

    # Run analysis and save
    summary = analyzer.analyze_and_save_all()

    # Print results
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print(f"\nSentiment Distribution:")
    print(f"  Positive: {summary['positive']:,} ({summary['positive_pct']:.1f}%)")
    print(f"  Negative: {summary['negative']:,} ({summary['negative_pct']:.1f}%)")
    print(f"  Neutral:  {summary['neutral']:,} ({summary['neutral_pct']:.1f}%)")
    print(f"\nAverage Scores:")
    print(f"  Sentiment score: {summary['avg_score']:.3f} (0=negative, 1=positive)")
    print(f"  Confidence: {summary['avg_confidence']:.3f}")
    print(f"\nMethod: {summary['method']}")

    # Verify database save
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM sentiment_analysis WHERE source_type = 'weibo'")
    final_count = cursor.fetchone()[0]
    conn.close()

    print(f"\nDatabase Status:")
    print(f"  Weibo sentiment records: {final_count}")
    print(f"  New/Updated records: {final_count - existing_count}")

    print("\n✅ All results saved to database!")
    print("=" * 70)

    # Show how to query the data
    print("\n📊 Query Examples:")
    print("-" * 70)
    print("SQL: SELECT * FROM sentiment_analysis WHERE source_type = 'weibo' AND sentiment = 'positive'")
    print("SQL: SELECT sentiment, COUNT(*) FROM sentiment_analysis WHERE source_type = 'weibo' GROUP BY sentiment")
    print("\nPython:")
    print("  from database import Database")
    print("  db = Database()")
    print("  conn = db.get_connection()")
    print("  cursor = conn.cursor()")
    print("  cursor.execute(\"SELECT * FROM sentiment_analysis WHERE source_type = 'weibo'\")")
    print("  results = cursor.fetchall()")
    print("=" * 70)


if __name__ == '__main__':
    main()
