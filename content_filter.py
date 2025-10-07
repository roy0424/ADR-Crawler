"""
Content filtering module for ADR crawler
Filters out irrelevant content based on keywords
"""
from typing import Dict, Optional
from config import RELEVANCE_KEYWORDS, EXCLUSION_KEYWORDS


class ContentFilter:
    def __init__(self):
        self.relevance_keywords = [k.lower() for k in RELEVANCE_KEYWORDS]
        self.exclusion_keywords = [k.lower() for k in EXCLUSION_KEYWORDS]

    def is_relevant(self, content: Dict) -> tuple[bool, str]:
        """
        Check if content is relevant to autonomous delivery robots

        Returns:
            (bool, str): (is_relevant, reason)
        """
        title = content.get('title', '').lower()
        description = content.get('description', '').lower()
        text_content = content.get('content', '').lower()

        # Combine all text for analysis
        full_text = f"{title} {description} {text_content}"

        # Check for exclusion keywords first
        for keyword in self.exclusion_keywords:
            if keyword in full_text:
                return False, f"Excluded: contains '{keyword}'"

        # Check for relevance keywords
        found_keywords = []
        for keyword in self.relevance_keywords:
            if keyword in full_text:
                found_keywords.append(keyword)

        # Require at least 2 relevance keywords for better accuracy
        if len(found_keywords) >= 2:
            return True, f"Relevant: found {len(found_keywords)} keywords ({', '.join(found_keywords[:3])})"
        else:
            return False, f"Not relevant: only {len(found_keywords)} relevance keyword(s) found"

    def filter_article(self, article: Dict, verbose: bool = True) -> Optional[Dict]:
        """
        Filter a single article

        Returns:
            Dict if relevant, None if not relevant
        """
        is_relevant, reason = self.is_relevant(article)

        if verbose:
            title = article.get('title', 'Unknown')[:60]
            if is_relevant:
                print(f"  ✓ {title}... - {reason}")
            else:
                print(f"  ✗ {title}... - {reason}")

        return article if is_relevant else None

    def filter_articles(self, articles: list[Dict], verbose: bool = True) -> list[Dict]:
        """
        Filter a list of articles

        Returns:
            List of relevant articles
        """
        if verbose:
            print(f"Filtering {len(articles)} articles...")

        filtered = []
        for article in articles:
            result = self.filter_article(article, verbose=verbose)
            if result:
                filtered.append(result)

        if verbose:
            print(f"Kept {len(filtered)}/{len(articles)} articles")

        return filtered
