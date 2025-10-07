"""
Remove non-English data from filtered datasets
Reverts non-English filtered data back to unfiltered category
"""
from database import Database
from typing import Dict

try:
    from langdetect import detect, LangDetectException
    LANGDETECT_AVAILABLE = True
except ImportError:
    print("Error: langdetect not installed. Run: pip install langdetect")
    exit(1)

def is_english(text: str) -> bool:
    """Check if text is in English"""
    if not text or len(text.strip()) < 10:
        return True  # Too short to detect, assume English

    try:
        lang = detect(text)
        return lang == 'en'
    except LangDetectException:
        return True  # If detection fails, assume English

def remove_non_english_data():
    """Remove non-English data from all filtered categories"""
    db = Database()
    conn = db.get_connection()
    cursor = conn.cursor()

    stats = {
        'twitter_posts': 0,
        'twitter_replies': 0,
        'reddit_posts': 0,
        'reddit_comments': 0
    }

    print("\n" + "="*80)
    print("🌍 Removing Non-English Data from Filtered Datasets")
    print("="*80)

    # Process Twitter posts (robot_delivery_filtered)
    print("\n📱 Processing Twitter posts (robot_delivery_filtered)...")
    cursor.execute("SELECT id, content FROM twitter_posts WHERE data_category = 'robot_delivery_filtered'")
    rows = cursor.fetchall()

    non_english_ids = []
    for row in rows:
        post_id, content = row[0], row[1]
        if not is_english(content):
            non_english_ids.append(post_id)

    if non_english_ids:
        placeholders = ','.join('?' * len(non_english_ids))
        cursor.execute(
            f"UPDATE twitter_posts SET data_category = 'robot_delivery' WHERE id IN ({placeholders})",
            non_english_ids
        )
        stats['twitter_posts'] = len(non_english_ids)

    conn.commit()
    print(f"  ✅ Removed {stats['twitter_posts']} non-English Twitter posts")

    # Process Twitter posts (human_delivery_issues_filtered)
    print("\n📱 Processing Twitter posts (human_delivery_issues_filtered)...")
    cursor.execute("SELECT id, content FROM twitter_posts WHERE data_category = 'human_delivery_issues_filtered'")
    rows = cursor.fetchall()

    non_english_ids = []
    for row in rows:
        post_id, content = row[0], row[1]
        if not is_english(content):
            non_english_ids.append(post_id)

    human_twitter = 0
    if non_english_ids:
        placeholders = ','.join('?' * len(non_english_ids))
        cursor.execute(
            f"UPDATE twitter_posts SET data_category = 'human_delivery_issues' WHERE id IN ({placeholders})",
            non_english_ids
        )
        human_twitter = len(non_english_ids)

    conn.commit()
    print(f"  ✅ Removed {human_twitter} non-English Twitter posts")

    # Process Twitter replies
    print("\n📱 Processing Twitter replies...")
    cursor.execute("SELECT id, content, data_category FROM twitter_replies WHERE data_category IN ('robot_delivery_filtered', 'human_delivery_issues_filtered')")
    rows = cursor.fetchall()

    updates = {'robot_delivery': [], 'human_delivery_issues': []}
    for row in rows:
        reply_id, content, current_category = row[0], row[1], row[2]
        if not is_english(content):
            original_category = current_category.replace('_filtered', '')
            updates[original_category].append(reply_id)
            stats['twitter_replies'] += 1

    for category, ids in updates.items():
        if ids:
            placeholders = ','.join('?' * len(ids))
            cursor.execute(
                f"UPDATE twitter_replies SET data_category = ? WHERE id IN ({placeholders})",
                [category] + ids
            )

    conn.commit()
    print(f"  ✅ Removed {stats['twitter_replies']} non-English Twitter replies")

    # Process Reddit posts (robot_delivery_filtered)
    print("\n💬 Processing Reddit posts (robot_delivery_filtered)...")
    cursor.execute("SELECT id, title, content FROM reddit_posts WHERE data_category = 'robot_delivery_filtered'")
    rows = cursor.fetchall()

    non_english_ids = []
    for row in rows:
        post_id, title, content = row[0], row[1], row[2] or ''
        full_text = f"{title} {content}"
        if not is_english(full_text):
            non_english_ids.append(post_id)

    if non_english_ids:
        placeholders = ','.join('?' * len(non_english_ids))
        cursor.execute(
            f"UPDATE reddit_posts SET data_category = 'robot_delivery' WHERE id IN ({placeholders})",
            non_english_ids
        )
        stats['reddit_posts'] = len(non_english_ids)

    conn.commit()
    print(f"  ✅ Removed {stats['reddit_posts']} non-English Reddit posts")

    # Process Reddit posts (human_delivery_issues_filtered)
    print("\n💬 Processing Reddit posts (human_delivery_issues_filtered)...")
    cursor.execute("SELECT id, title, content FROM reddit_posts WHERE data_category = 'human_delivery_issues_filtered'")
    rows = cursor.fetchall()

    non_english_ids = []
    for row in rows:
        post_id, title, content = row[0], row[1], row[2] or ''
        full_text = f"{title} {content}"
        if not is_english(full_text):
            non_english_ids.append(post_id)

    human_reddit = 0
    if non_english_ids:
        placeholders = ','.join('?' * len(non_english_ids))
        cursor.execute(
            f"UPDATE reddit_posts SET data_category = 'human_delivery_issues' WHERE id IN ({placeholders})",
            non_english_ids
        )
        human_reddit = len(non_english_ids)

    conn.commit()
    print(f"  ✅ Removed {human_reddit} non-English Reddit posts")

    # Process Reddit comments
    print("\n💬 Processing Reddit comments...")
    cursor.execute("SELECT id, content, data_category FROM reddit_comments WHERE data_category IN ('robot_delivery_filtered', 'human_delivery_issues_filtered')")
    rows = cursor.fetchall()

    updates = {'robot_delivery': [], 'human_delivery_issues': []}
    for row in rows:
        comment_id, content, current_category = row[0], row[1], row[2]
        if not is_english(content):
            original_category = current_category.replace('_filtered', '')
            updates[original_category].append(comment_id)
            stats['reddit_comments'] += 1

    for category, ids in updates.items():
        if ids:
            placeholders = ','.join('?' * len(ids))
            cursor.execute(
                f"UPDATE reddit_comments SET data_category = ? WHERE id IN ({placeholders})",
                [category] + ids
            )

    conn.commit()
    print(f"  ✅ Removed {stats['reddit_comments']} non-English Reddit comments")

    conn.close()

    total = sum(stats.values())

    print("\n" + "="*80)
    print("📊 Non-English Data Removal Summary")
    print("="*80)
    print(f"Twitter: {stats['twitter_posts'] + human_twitter} posts, {stats['twitter_replies']} replies")
    print(f"Reddit: {stats['reddit_posts'] + human_reddit} posts, {stats['reddit_comments']} comments")
    print(f"Total removed: {total} items")
    print("="*80)

if __name__ == '__main__':
    remove_non_english_data()
