"""
View data statistics by category
"""
from database import Database

def view_category_stats():
    """Display statistics grouped by data category"""
    db = Database()

    print("\n" + "="*80)
    print("📊 Data Category Statistics")
    print("="*80)

    stats = db.get_category_stats()

    if not stats:
        print("\n⚠️  No data found in database")
        return

    # Display results
    print("\n📱 Twitter Posts:")
    if 'twitter' in stats and stats['twitter']:
        for category, count in stats['twitter'].items():
            print(f"  {category}: {count} posts")
    else:
        print("  No data")

    print("\n💬 Twitter Replies:")
    if 'twitter_replies' in stats and stats['twitter_replies']:
        for category, count in stats['twitter_replies'].items():
            print(f"  {category}: {count} replies")
    else:
        print("  No data")

    print("\n🔴 Reddit Posts:")
    if 'reddit' in stats and stats['reddit']:
        for category, count in stats['reddit'].items():
            print(f"  {category}: {count} posts")
    else:
        print("  No data")

    print("\n💭 Reddit Comments:")
    if 'reddit_comments' in stats and stats['reddit_comments']:
        for category, count in stats['reddit_comments'].items():
            print(f"  {category}: {count} comments")
    else:
        print("  No data")

    print("\n📰 BBC Articles:")
    if 'bbc' in stats and stats['bbc']:
        for category, count in stats['bbc'].items():
            print(f"  {category}: {count} articles")
    else:
        print("  No data")

    # Calculate totals
    print("\n" + "="*80)
    print("📈 Total by Category:")
    print("="*80)

    category_totals = {}
    for platform_stats in stats.values():
        for category, count in platform_stats.items():
            category_totals[category] = category_totals.get(category, 0) + count

    for category, total in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
        print(f"  {category}: {total:,} items")

    print("\n" + "="*80)


if __name__ == '__main__':
    view_category_stats()
