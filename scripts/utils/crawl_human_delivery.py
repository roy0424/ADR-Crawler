"""
Crawl data about human delivery issues
Saves ALL raw data first, categorization happens later
"""
from crawlers import TwitterCrawler, RedditCrawler
from config import HUMAN_DELIVERY_KEYWORDS

def crawl_human_delivery_issues():
    """Crawl Twitter and Reddit for human delivery data (saves ALL raw data)"""

    print("\n" + "="*80)
    print("🚚 Crawling Human Delivery Data (Raw)")
    print("="*80)
    print("\n📝 Note: ALL data will be saved without filtering")
    print("   Use 'python update_data_category.py' later to categorize meaningful data\n")

    # Twitter crawler
    print("\n📱 Starting Twitter crawler...")
    twitter = TwitterCrawler()
    twitter_saved = twitter.crawl(keywords=HUMAN_DELIVERY_KEYWORDS)
    print(f"\n✅ Twitter: Saved {twitter_saved} raw tweets")

    # Reddit crawler
    print("\n📱 Starting Reddit crawler...")
    reddit = RedditCrawler()
    reddit_saved = reddit.crawl(
        keywords=HUMAN_DELIVERY_KEYWORDS,
        subreddits=['all', 'doordash', 'UberEATS', 'couriersofreddit', 'deliverydrivers']
    )
    print(f"\n✅ Reddit: Saved {reddit_saved} raw posts")

    print("\n" + "="*80)
    print("✅ Raw data collection completed!")
    print(f"   Total raw data saved: {twitter_saved + reddit_saved}")
    print("\n📌 Next step: Run 'python update_data_category.py' to categorize meaningful data")
    print("="*80)


if __name__ == '__main__':
    crawl_human_delivery_issues()
