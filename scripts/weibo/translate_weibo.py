#!/usr/bin/env python
"""
Translate Weibo posts from Chinese to English using OpenAI GPT
"""
import sys
from sentiment_analyzer_chinese import ChineseSentimentAnalyzer


def main():
    """Translate all Weibo posts"""
    analyzer = ChineseSentimentAnalyzer()

    if not analyzer.openai_available:
        print("\n❌ OpenAI API not available!")
        print("Please install: pip install openai")
        print("And set OPENAI_API_KEY in your .env file")
        sys.exit(1)

    print("\n⚠️  Translation will use OpenAI GPT-4o (최고 품질)")
    print("Estimated cost: ~$0.89 for 707 posts")
    print("Rate: ~1 post/second with 1 second delay")
    print("Estimated time: ~12 minutes")
    print("Model: GPT-4o (best quality for Chinese→English)\n")

    response = input("Proceed with translation? (y/n): ")
    if response.lower() != 'y':
        print("Aborting.")
        sys.exit(0)

    # Run translation
    stats = analyzer.translate_all_weibo_posts(batch_size=10, delay=1.0)

    print(f"\n✅ Translation complete!")
    print(f"Total posts: {stats['total']}")
    print(f"Successfully translated: {stats['translated']}")
    print(f"Failed: {stats['failed']}")
    print(f"Time: {stats['elapsed_minutes']:.1f} minutes")


if __name__ == '__main__':
    main()
