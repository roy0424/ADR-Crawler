"""
Data preprocessing script
Filters raw data and updates categories to mark filtered/processed data
"""
from database import Database
from typing import Dict, List

class DataPreprocessor:
    def __init__(self):
        self.db = Database()

        # Try to import language detection
        self.langdetect_available = False
        try:
            from langdetect import detect, LangDetectException
            self.detect_lang = detect
            self.LangDetectException = LangDetectException
            self.langdetect_available = True
        except ImportError:
            print("Warning: langdetect not installed. Run: pip install langdetect")
            print("Language filtering will be skipped.")

        # Robot/Drone delivery keywords (for filtering robot_delivery → robot_delivery_filtered)
        self.robot_keywords = [
            'robot', 'robots', 'robotic', 'autonomous',
            'drone', 'drones', 'uav', 'aerial delivery',
            'starship', 'nuro', 'serve robotics',
            'delivery robot', 'delivery drone',
            'self-driving delivery', 'autonomous delivery'
        ]

        # Human delivery negative issue keywords (for filtering human_delivery_issues → human_delivery_issues_filtered)
        self.human_negative_keywords = [
            # Pay/Wage issues
            'low pay', 'low wage', 'poor pay', 'unpaid', 'no tip', 'bad tip',
            'wage theft', 'underpaid', 'minimum wage',

            # Working conditions
            'overwork', 'long hours', 'no break', 'exhausted', 'burned out',
            'unsafe', 'dangerous', 'accident', 'injury', 'injured',
            'no benefits', 'no insurance', 'no healthcare',

            # Job quality
            'exploitation', 'exploited', 'mistreatment', 'abuse', 'harass',
            'fired', 'terminated', 'deactivated',
            'gig economy', 'no job security', 'unstable',

            # Service quality issues
            'late delivery', 'delayed', 'slow delivery', 'missing order',
            'wrong order', 'cold food', 'bad service',

            # Problems/Issues
            'problem', 'issue', 'complaint', 'terrible', 'worst',
            'awful', 'horrible', 'frustrat', 'angry',

            # Shortage/Availability
            'shortage', 'cant find driver', "can't find driver", 'no driver',
            'driver quit', 'quit'
        ]

        # Exclusion keywords (NOT negative issues)
        self.exclusion_keywords = [
            'success', 'successful', 'great service', 'excellent',
            'best delivery', 'fast delivery', 'quick delivery',
            'thank you', 'appreciate', 'love this'
        ]

    def is_english(self, text: str) -> bool:
        """Check if text is in English"""
        if not self.langdetect_available or not text or len(text.strip()) < 10:
            return True  # Default to True if detection unavailable or text too short

        try:
            lang = self.detect_lang(text)
            return lang == 'en'
        except self.LangDetectException:
            return True  # If detection fails, assume English

    def is_robot_delivery_content(self, text: str) -> bool:
        """Check if content is about robot/drone delivery and in English"""
        # First check if text is in English
        if not self.is_english(text):
            return False

        text_lower = text.lower()

        # Check if contains robot/drone keywords
        keyword_count = sum(1 for kw in self.robot_keywords if kw in text_lower)

        return keyword_count >= 2  # At least 2 keywords for relevance

    def is_negative_human_delivery(self, text: str) -> bool:
        """Check if content is about negative human delivery issues and in English"""
        # First check if text is in English
        if not self.is_english(text):
            return False

        text_lower = text.lower()

        # Check for exclusion (positive content)
        for excl_kw in self.exclusion_keywords:
            if excl_kw in text_lower:
                return False

        # Check for negative keywords
        negative_count = sum(1 for kw in self.human_negative_keywords if kw in text_lower)

        return negative_count >= 2  # At least 2 negative keywords

    def preprocess_robot_delivery(self) -> Dict[str, int]:
        """
        Preprocess robot_delivery data → robot_delivery_filtered
        Returns: statistics dict
        """
        print("\n" + "="*80)
        print("🤖 Preprocessing Robot/Drone Delivery Data")
        print("="*80)

        stats = {
            'twitter_posts': 0,
            'twitter_replies': 0,
            'reddit_posts': 0,
            'reddit_comments': 0,
            'total': 0
        }

        # Process Twitter posts
        print("\n📱 Processing Twitter posts...")
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id, content FROM twitter_posts WHERE data_category = 'robot_delivery'")
        for row in cursor.fetchall():
            post_id, content = row[0], row[1]

            if self.is_robot_delivery_content(content):
                cursor.execute(
                    "UPDATE twitter_posts SET data_category = 'robot_delivery_filtered' WHERE id = ?",
                    (post_id,)
                )
                stats['twitter_posts'] += 1

        conn.commit()
        print(f"  ✅ Filtered {stats['twitter_posts']} Twitter posts")

        # Process Twitter replies - automatically include replies from filtered posts
        print("\n📱 Processing Twitter replies (based on filtered posts)...")
        cursor.execute("""
            UPDATE twitter_replies
            SET data_category = 'robot_delivery_filtered'
            WHERE tweet_id IN (
                SELECT tweet_id FROM twitter_posts WHERE data_category = 'robot_delivery_filtered'
            ) AND data_category = 'robot_delivery'
        """)
        stats['twitter_replies'] = cursor.rowcount
        conn.commit()
        print(f"  ✅ Filtered {stats['twitter_replies']} Twitter replies (from filtered posts)")

        # Process Reddit posts
        print("\n💬 Processing Reddit posts...")
        cursor.execute("SELECT id, title, content FROM reddit_posts WHERE data_category = 'robot_delivery'")
        for row in cursor.fetchall():
            post_id, title, content = row[0], row[1], row[2] or ''
            full_text = f"{title} {content}"

            if self.is_robot_delivery_content(full_text):
                cursor.execute(
                    "UPDATE reddit_posts SET data_category = 'robot_delivery_filtered' WHERE id = ?",
                    (post_id,)
                )
                stats['reddit_posts'] += 1

        conn.commit()
        print(f"  ✅ Filtered {stats['reddit_posts']} Reddit posts")

        # Process Reddit comments - automatically include comments from filtered posts
        print("\n💬 Processing Reddit comments (based on filtered posts)...")
        cursor.execute("""
            UPDATE reddit_comments
            SET data_category = 'robot_delivery_filtered'
            WHERE post_id IN (
                SELECT post_id FROM reddit_posts WHERE data_category = 'robot_delivery_filtered'
            ) AND data_category = 'robot_delivery'
        """)
        stats['reddit_comments'] = cursor.rowcount
        conn.commit()
        print(f"  ✅ Filtered {stats['reddit_comments']} Reddit comments (from filtered posts)")

        conn.close()

        stats['total'] = sum(stats.values()) - stats['total']  # Exclude 'total' key itself

        print("\n" + "="*80)
        print(f"✅ Robot/Drone Delivery Preprocessing Complete!")
        print(f"   Total filtered: {stats['total']} items")
        print("="*80)

        return stats

    def preprocess_human_delivery_issues(self) -> Dict[str, int]:
        """
        Preprocess human_delivery_issues data → human_delivery_issues_filtered
        Only keeps negative/problematic content
        Returns: statistics dict
        """
        print("\n" + "="*80)
        print("🚚 Preprocessing Human Delivery Issues (Negative Issues Only)")
        print("="*80)

        stats = {
            'twitter_posts': 0,
            'twitter_replies': 0,
            'reddit_posts': 0,
            'reddit_comments': 0,
            'total': 0
        }

        # Process Twitter posts
        print("\n📱 Processing Twitter posts...")
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id, content FROM twitter_posts WHERE data_category = 'human_delivery_issues'")
        for row in cursor.fetchall():
            post_id, content = row[0], row[1]

            if self.is_negative_human_delivery(content):
                cursor.execute(
                    "UPDATE twitter_posts SET data_category = 'human_delivery_issues_filtered' WHERE id = ?",
                    (post_id,)
                )
                stats['twitter_posts'] += 1

        conn.commit()
        print(f"  ✅ Filtered {stats['twitter_posts']} Twitter posts (negative issues)")

        # Process Twitter replies - automatically include replies from filtered posts
        print("\n📱 Processing Twitter replies (based on filtered posts)...")
        cursor.execute("""
            UPDATE twitter_replies
            SET data_category = 'human_delivery_issues_filtered'
            WHERE tweet_id IN (
                SELECT tweet_id FROM twitter_posts WHERE data_category = 'human_delivery_issues_filtered'
            ) AND data_category = 'human_delivery_issues'
        """)
        stats['twitter_replies'] = cursor.rowcount
        conn.commit()
        print(f"  ✅ Filtered {stats['twitter_replies']} Twitter replies (from filtered posts)")

        # Process Reddit posts
        print("\n💬 Processing Reddit posts...")
        cursor.execute("SELECT id, title, content FROM reddit_posts WHERE data_category = 'human_delivery_issues'")
        for row in cursor.fetchall():
            post_id, title, content = row[0], row[1], row[2] or ''
            full_text = f"{title} {content}"

            if self.is_negative_human_delivery(full_text):
                cursor.execute(
                    "UPDATE reddit_posts SET data_category = 'human_delivery_issues_filtered' WHERE id = ?",
                    (post_id,)
                )
                stats['reddit_posts'] += 1

        conn.commit()
        print(f"  ✅ Filtered {stats['reddit_posts']} Reddit posts (negative issues)")

        # Process Reddit comments - automatically include comments from filtered posts
        print("\n💬 Processing Reddit comments (based on filtered posts)...")
        cursor.execute("""
            UPDATE reddit_comments
            SET data_category = 'human_delivery_issues_filtered'
            WHERE post_id IN (
                SELECT post_id FROM reddit_posts WHERE data_category = 'human_delivery_issues_filtered'
            ) AND data_category = 'human_delivery_issues'
        """)
        stats['reddit_comments'] = cursor.rowcount
        conn.commit()
        print(f"  ✅ Filtered {stats['reddit_comments']} Reddit comments (from filtered posts)")

        conn.close()

        stats['total'] = sum(stats.values()) - stats['total']

        print("\n" + "="*80)
        print(f"✅ Human Delivery Issues Preprocessing Complete!")
        print(f"   Total filtered: {stats['total']} items (negative issues only)")
        print("="*80)

        return stats

    def run_all(self):
        """Run all preprocessing tasks"""
        print("\n" + "="*80)
        print("🔧 Starting Data Preprocessing")
        print("="*80)

        # Preprocess robot delivery
        robot_stats = self.preprocess_robot_delivery()

        # Preprocess human delivery issues
        human_stats = self.preprocess_human_delivery_issues()

        # Print summary
        print("\n" + "="*80)
        print("📊 Preprocessing Summary")
        print("="*80)
        print(f"\n🤖 Robot/Drone Delivery:")
        print(f"   Twitter: {robot_stats['twitter_posts']} posts, {robot_stats['twitter_replies']} replies")
        print(f"   Reddit: {robot_stats['reddit_posts']} posts, {robot_stats['reddit_comments']} comments")
        print(f"   Total: {robot_stats['total']} items")

        print(f"\n🚚 Human Delivery Issues (Negative):")
        print(f"   Twitter: {human_stats['twitter_posts']} posts, {human_stats['twitter_replies']} replies")
        print(f"   Reddit: {human_stats['reddit_posts']} posts, {human_stats['reddit_comments']} comments")
        print(f"   Total: {human_stats['total']} items")

        print("\n" + "="*80)
        print("✅ All preprocessing tasks completed!")
        print("="*80)


if __name__ == '__main__':
    preprocessor = DataPreprocessor()
    preprocessor.run_all()
