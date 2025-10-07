"""
Main crawler orchestrator for ADR data collection
"""
import argparse
import sys
from datetime import datetime

from crawlers import TwitterCrawler, BBCCrawler, RedditCrawler
from database import Database


class ADRCrawler:
    def __init__(self):
        self.twitter = TwitterCrawler()
        self.bbc = BBCCrawler()
        self.reddit = RedditCrawler()
        self.db = Database()

    def crawl_all(self):
        """Run all crawlers"""
        print(f"\n{'='*60}")
        print(f"Starting ADR Data Crawler - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        results = {
            'twitter': 0,
            'bbc': 0,
            'reddit': 0
        }

        # Crawl Twitter/X
        print("\n[1/3] Crawling Twitter/X...")
        print("-" * 60)
        try:
            results['twitter'] = self.twitter.crawl()
        except Exception as e:
            print(f"Error crawling Twitter: {e}")

        # Crawl BBC
        print("\n[2/3] Crawling BBC News...")
        print("-" * 60)
        try:
            results['bbc'] = self.bbc.crawl()
        except Exception as e:
            print(f"Error crawling BBC: {e}")

        # Crawl Reddit
        print("\n[3/3] Crawling Reddit...")
        print("-" * 60)
        try:
            results['reddit'] = self.reddit.crawl()
        except Exception as e:
            print(f"Error crawling Reddit: {e}")

        # Print summary
        print(f"\n{'='*60}")
        print("Crawling Summary")
        print(f"{'='*60}")
        print(f"Twitter posts saved: {results['twitter']}")
        print(f"BBC articles saved:  {results['bbc']}")
        print(f"Reddit posts saved:  {results['reddit']}")
        print(f"Total items saved:   {sum(results.values())}")
        print(f"{'='*60}\n")

    def show_stats(self):
        """Show database statistics"""
        twitter_posts = len(self.db.get_all_twitter_posts())
        bbc_articles = len(self.db.get_all_articles())
        reddit_posts = len(self.db.get_all_reddit_posts())

        print(f"\n{'='*60}")
        print("Database Statistics")
        print(f"{'='*60}")
        print(f"Twitter posts:  {twitter_posts}")
        print(f"BBC articles:   {bbc_articles}")
        print(f"Reddit posts:   {reddit_posts}")
        print(f"Total items:    {twitter_posts + bbc_articles + reddit_posts}")
        print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description='ADR (Autonomous Delivery Robot) Data Crawler'
    )

    parser.add_argument(
        '--source',
        choices=['all', 'twitter', 'bbc', 'reddit'],
        default='all',
        help='Data source to crawl (default: all)'
    )

    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show database statistics'
    )

    args = parser.parse_args()

    crawler = ADRCrawler()

    if args.stats:
        crawler.show_stats()
        return

    if args.source == 'all':
        crawler.crawl_all()
    elif args.source == 'twitter':
        print("\nCrawling Twitter/X...")
        print("-" * 60)
        result = crawler.twitter.crawl()
        print(f"\nSaved {result} new Twitter posts")
    elif args.source == 'bbc':
        print("\nCrawling BBC News...")
        print("-" * 60)
        result = crawler.bbc.crawl()
        print(f"\nSaved {result} new BBC articles")
    elif args.source == 'reddit':
        print("\nCrawling Reddit...")
        print("-" * 60)
        result = crawler.reddit.crawl()
        print(f"\nSaved {result} new Reddit posts")


if __name__ == "__main__":
    main()
