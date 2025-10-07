"""
View crawled data from database
"""
import argparse
from database import Database


def view_twitter_posts(db, limit=10):
    """View Twitter posts"""
    posts = db.get_all_twitter_posts()

    print(f"\n{'='*80}")
    print(f"Twitter Posts (Total: {len(posts)})")
    print(f"{'='*80}\n")

    for i, post in enumerate(posts[:limit], 1):
        print(f"[{i}] {post['username']} (@{post['posted_date'][:10]})")
        print(f"    {post['content'][:100]}...")
        print(f"    ❤️ {post['likes']} | 🔁 {post['retweets']} | 💬 {post['replies']}")
        print(f"    URL: {post['url']}")
        print()


def view_bbc_articles(db, limit=10):
    """View BBC articles"""
    articles = db.get_all_articles()

    print(f"\n{'='*80}")
    print(f"BBC Articles (Total: {len(articles)})")
    print(f"{'='*80}\n")

    for i, article in enumerate(articles[:limit], 1):
        print(f"[{i}] {article['title']}")
        print(f"    Author: {article['author'] or 'Unknown'}")
        print(f"    Published: {article['published_date'][:10] if article['published_date'] else 'N/A'}")
        print(f"    Content: {article['content'][:150]}...")
        print(f"    URL: {article['url']}")
        print()


def view_reddit_posts(db, limit=10):
    """View Reddit posts"""
    posts = db.get_all_reddit_posts()

    print(f"\n{'='*80}")
    print(f"Reddit Posts (Total: {len(posts)})")
    print(f"{'='*80}\n")

    for i, post in enumerate(posts[:limit], 1):
        print(f"[{i}] r/{post['subreddit']} - {post['title']}")
        print(f"    By: u/{post['author']}")
        print(f"    Score: {post['score']} | Comments: {post['num_comments']}")
        print(f"    Posted: {post['posted_date'][:10] if post['posted_date'] else 'N/A'}")
        if post['content']:
            print(f"    Content: {post['content'][:150]}...")
        print(f"    URL: {post['url']}")
        print()


def main():
    parser = argparse.ArgumentParser(description='View crawled ADR data')

    parser.add_argument(
        '--source',
        choices=['all', 'twitter', 'bbc', 'reddit'],
        default='all',
        help='Data source to view (default: all)'
    )

    parser.add_argument(
        '--limit',
        type=int,
        default=10,
        help='Number of items to display (default: 10)'
    )

    args = parser.parse_args()
    db = Database()

    if args.source == 'all':
        view_twitter_posts(db, args.limit)
        view_bbc_articles(db, args.limit)
        view_reddit_posts(db, args.limit)
    elif args.source == 'twitter':
        view_twitter_posts(db, args.limit)
    elif args.source == 'bbc':
        view_bbc_articles(db, args.limit)
    elif args.source == 'reddit':
        view_reddit_posts(db, args.limit)


if __name__ == "__main__":
    main()
