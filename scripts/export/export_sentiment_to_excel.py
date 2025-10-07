"""
Export sentiment analysis results to Excel
Includes both analysis results and original data
"""
from sentiment_analyzer import SentimentAnalyzer
import pandas as pd
from datetime import datetime

def export_to_excel(output_file='sentiment_analysis_results.xlsx'):
    """Export all sentiment analysis results to Excel"""

    print("\n" + "="*80)
    print("📊 Exporting Sentiment Analysis Results to Excel")
    print("="*80)

    analyzer = SentimentAnalyzer()

    # Analyze all data
    print("\n🔍 Analyzing Twitter posts...")
    twitter_posts = analyzer.analyze_twitter_posts('robot_delivery_filtered')

    print("🔍 Analyzing Twitter replies...")
    twitter_replies = analyzer.analyze_twitter_replies('robot_delivery_filtered')

    print("🔍 Analyzing Reddit posts...")
    reddit_posts = analyzer.analyze_reddit_posts('robot_delivery_filtered')

    print("🔍 Analyzing Reddit comments...")
    reddit_comments = analyzer.analyze_reddit_comments('robot_delivery_filtered')

    # Create Excel writer
    print(f"\n📝 Creating Excel file: {output_file}")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:

        # Sheet 1: Summary Statistics
        print("  ✅ Writing Summary sheet...")
        summary_data = {
            'Data Source': ['Twitter Posts', 'Twitter Replies', 'Reddit Posts', 'Reddit Comments', 'TOTAL'],
            'Total Count': [
                len(twitter_posts),
                len(twitter_replies),
                len(reddit_posts),
                len(reddit_comments),
                len(twitter_posts) + len(twitter_replies) + len(reddit_posts) + len(reddit_comments)
            ],
            'Positive': [
                sum(1 for p in twitter_posts if p['sentiment'] == 'positive'),
                sum(1 for p in twitter_replies if p['sentiment'] == 'positive'),
                sum(1 for p in reddit_posts if p['sentiment'] == 'positive'),
                sum(1 for p in reddit_comments if p['sentiment'] == 'positive'),
                0  # Will calculate
            ],
            'Negative': [
                sum(1 for p in twitter_posts if p['sentiment'] == 'negative'),
                sum(1 for p in twitter_replies if p['sentiment'] == 'negative'),
                sum(1 for p in reddit_posts if p['sentiment'] == 'negative'),
                sum(1 for p in reddit_comments if p['sentiment'] == 'negative'),
                0  # Will calculate
            ],
            'Neutral': [
                sum(1 for p in twitter_posts if p['sentiment'] == 'neutral'),
                sum(1 for p in twitter_replies if p['sentiment'] == 'neutral'),
                sum(1 for p in reddit_posts if p['sentiment'] == 'neutral'),
                sum(1 for p in reddit_comments if p['sentiment'] == 'neutral'),
                0  # Will calculate
            ],
            'Avg VADER Score': [
                sum(p.get('vader_score', 0) for p in twitter_posts) / len(twitter_posts) if twitter_posts else 0,
                sum(p.get('vader_score', 0) for p in twitter_replies) / len(twitter_replies) if twitter_replies else 0,
                sum(p.get('vader_score', 0) for p in reddit_posts) / len(reddit_posts) if reddit_posts else 0,
                sum(p.get('vader_score', 0) for p in reddit_comments) / len(reddit_comments) if reddit_comments else 0,
                0  # Will calculate
            ]
        }

        # Calculate totals
        summary_data['Positive'][4] = sum(summary_data['Positive'][:4])
        summary_data['Negative'][4] = sum(summary_data['Negative'][:4])
        summary_data['Neutral'][4] = sum(summary_data['Neutral'][:4])

        # Calculate percentages
        for i in range(5):
            total = summary_data['Total Count'][i]
            if total > 0:
                summary_data['Positive'][i] = f"{summary_data['Positive'][i]} ({summary_data['Positive'][i]/total*100:.1f}%)"
                summary_data['Negative'][i] = f"{summary_data['Negative'][i]} ({summary_data['Negative'][i]/total*100:.1f}%)"
                summary_data['Neutral'][i] = f"{summary_data['Neutral'][i]} ({summary_data['Neutral'][i]/total*100:.1f}%)"

        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)

        # Sheet 2: Twitter Posts
        print("  ✅ Writing Twitter Posts sheet...")
        if twitter_posts:
            twitter_posts_df = pd.DataFrame(twitter_posts)
            # Reorder columns - sentiment analysis first, then all other data
            priority_cols = ['sentiment', 'vader_score', 'textblob_score', 'confidence', 'method',
                           'tweet_id', 'username', 'content', 'likes', 'retweets', 'posted_date']
            other_cols = [c for c in twitter_posts_df.columns if c not in priority_cols]
            ordered_cols = [c for c in priority_cols if c in twitter_posts_df.columns] + other_cols
            twitter_posts_df = twitter_posts_df[ordered_cols]
            twitter_posts_df.to_excel(writer, sheet_name='Twitter Posts', index=False)

        # Sheet 3: Twitter Replies
        print("  ✅ Writing Twitter Replies sheet...")
        if twitter_replies:
            twitter_replies_df = pd.DataFrame(twitter_replies)
            priority_cols = ['sentiment', 'vader_score', 'confidence',
                           'reply_id', 'tweet_id', 'username', 'content']
            other_cols = [c for c in twitter_replies_df.columns if c not in priority_cols]
            ordered_cols = [c for c in priority_cols if c in twitter_replies_df.columns] + other_cols
            twitter_replies_df = twitter_replies_df[ordered_cols]
            twitter_replies_df.to_excel(writer, sheet_name='Twitter Replies', index=False)

        # Sheet 4: Reddit Posts
        print("  ✅ Writing Reddit Posts sheet...")
        if reddit_posts:
            reddit_posts_df = pd.DataFrame(reddit_posts)
            priority_cols = ['sentiment', 'vader_score', 'textblob_score', 'confidence', 'method',
                           'post_id', 'subreddit', 'title', 'content', 'score', 'num_comments', 'posted_date']
            other_cols = [c for c in reddit_posts_df.columns if c not in priority_cols]
            ordered_cols = [c for c in priority_cols if c in reddit_posts_df.columns] + other_cols
            reddit_posts_df = reddit_posts_df[ordered_cols]
            reddit_posts_df.to_excel(writer, sheet_name='Reddit Posts', index=False)

        # Sheet 5: Reddit Comments
        print("  ✅ Writing Reddit Comments sheet...")
        if reddit_comments:
            reddit_comments_df = pd.DataFrame(reddit_comments)
            priority_cols = ['sentiment', 'vader_score', 'confidence',
                           'comment_id', 'post_id', 'author', 'content', 'score']
            other_cols = [c for c in reddit_comments_df.columns if c not in priority_cols]
            ordered_cols = [c for c in priority_cols if c in reddit_comments_df.columns] + other_cols
            reddit_comments_df = reddit_comments_df[ordered_cols]
            reddit_comments_df.to_excel(writer, sheet_name='Reddit Comments', index=False)

    print("\n" + "="*80)
    print(f"✅ Excel file created successfully: {output_file}")
    print("="*80)

    print("\n📋 File Contents:")
    print("  - Summary: Overall statistics")
    print(f"  - Twitter Posts: {len(twitter_posts)} posts")
    print(f"  - Twitter Replies: {len(twitter_replies)} replies")
    print(f"  - Reddit Posts: {len(reddit_posts)} posts")
    print(f"  - Reddit Comments: {len(reddit_comments)} comments")
    print(f"  - Total: {len(twitter_posts) + len(twitter_replies) + len(reddit_posts) + len(reddit_comments)} items")

    return output_file

if __name__ == '__main__':
    # Generate filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f'sentiment_analysis_{timestamp}.xlsx'

    export_to_excel(output_file)
