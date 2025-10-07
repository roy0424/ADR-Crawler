"""
Convert analysis_results.json to Excel file
"""
import json
import pandas as pd
from datetime import datetime

def json_to_excel(json_file='analysis_results.json', output_file=None):
    """Convert analysis_results.json to Excel with all data"""

    if output_file is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f'analysis_results_{timestamp}.xlsx'

    print("\n" + "="*80)
    print("📊 Converting analysis_results.json to Excel")
    print("="*80)

    # Load JSON
    print(f"\n📂 Loading {json_file}...")
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Create Excel writer
    print(f"\n📝 Creating Excel file: {output_file}")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:

        # Sheet 1: Summary Statistics
        print("  ✅ Writing Summary sheet...")
        if 'summary' in data:
            summary_rows = []

            # Overall summary
            if 'overall' in data['summary']:
                overall = data['summary']['overall']
                summary_rows.append({
                    'Category': 'OVERALL',
                    'Total': overall.get('total', 0),
                    'Positive': f"{overall.get('positive', 0)} ({overall.get('positive_pct', 0):.1f}%)",
                    'Negative': f"{overall.get('negative', 0)} ({overall.get('negative_pct', 0):.1f}%)",
                    'Neutral': f"{overall.get('neutral', 0)} ({overall.get('neutral_pct', 0):.1f}%)",
                    'Avg VADER Score': f"{overall.get('avg_vader_score', 0):.3f}"
                })

            # Individual categories
            for category in ['twitter_posts', 'twitter_replies', 'reddit_posts', 'reddit_comments']:
                if category in data['summary']:
                    cat_data = data['summary'][category]
                    summary_rows.append({
                        'Category': category.replace('_', ' ').title(),
                        'Total': cat_data.get('total', 0),
                        'Positive': f"{cat_data.get('positive', 0)} ({cat_data.get('positive_pct', 0):.1f}%)",
                        'Negative': f"{cat_data.get('negative', 0)} ({cat_data.get('negative_pct', 0):.1f}%)",
                        'Neutral': f"{cat_data.get('neutral', 0)} ({cat_data.get('neutral_pct', 0):.1f}%)",
                        'Avg VADER Score': f"{cat_data.get('avg_vader_score', 0):.3f}"
                    })

            summary_df = pd.DataFrame(summary_rows)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)

        # Sheet 2: Topics
        print("  ✅ Writing Topics sheet...")
        if 'topics' in data:
            topics_df = pd.DataFrame(data['topics']).T
            topics_df.index.name = 'Topic'
            topics_df.reset_index(inplace=True)
            topics_df.to_excel(writer, sheet_name='Topics', index=False)

        # Sheet 3: Keywords (Twitter)
        print("  ✅ Writing Keywords - Twitter sheet...")
        if 'keywords' in data and 'twitter' in data['keywords']:
            twitter_kw_data = data['keywords']['twitter']
            if 'keywords' in twitter_kw_data and isinstance(twitter_kw_data['keywords'], list):
                twitter_keywords = []
                for keyword_item in twitter_kw_data['keywords']:
                    if isinstance(keyword_item, list) and len(keyword_item) >= 2:
                        twitter_keywords.append({
                            'Keyword': keyword_item[0],
                            'Frequency': keyword_item[1]
                        })
                if twitter_keywords:
                    twitter_kw_df = pd.DataFrame(twitter_keywords)
                    twitter_kw_df.to_excel(writer, sheet_name='Keywords - Twitter', index=False)

        # Sheet 4: Keywords (Reddit)
        print("  ✅ Writing Keywords - Reddit sheet...")
        if 'keywords' in data and 'reddit' in data['keywords']:
            reddit_kw_data = data['keywords']['reddit']
            if 'keywords' in reddit_kw_data and isinstance(reddit_kw_data['keywords'], list):
                reddit_keywords = []
                for keyword_item in reddit_kw_data['keywords']:
                    if isinstance(keyword_item, list) and len(keyword_item) >= 2:
                        reddit_keywords.append({
                            'Keyword': keyword_item[0],
                            'Frequency': keyword_item[1]
                        })
                if reddit_keywords:
                    reddit_kw_df = pd.DataFrame(reddit_keywords)
                    reddit_kw_df.to_excel(writer, sheet_name='Keywords - Reddit', index=False)

        # Sheet 5: Filtering Stats
        print("  ✅ Writing Filtering Stats sheet...")
        if 'filtering_stats' in data:
            filtering_rows = []
            for category, stats in data['filtering_stats'].items():
                filtering_rows.append({
                    'Category': category.replace('_', ' ').title(),
                    'Total': stats.get('total', 0),
                    'Filtered': stats.get('filtered', 0),
                    'Filter Rate': f"{stats.get('filter_rate', 0):.1f}%"
                })
            filtering_df = pd.DataFrame(filtering_rows)
            filtering_df.to_excel(writer, sheet_name='Filtering Stats', index=False)

        # Sheet 6: Concerns & Features
        print("  ✅ Writing Concerns & Features sheet...")
        if 'concerns_features' in data:
            cf_data = data['concerns_features']

            # Top concerns
            concerns = []
            if 'top_concerns' in cf_data:
                for concern in cf_data['top_concerns']:
                    concerns.append({
                        'Type': 'Concern',
                        'Item': concern.get('concern', ''),
                        'Mentions': concern.get('mentions', 0),
                        'Avg Sentiment': f"{concern.get('avg_sentiment', 0):.3f}"
                    })

            # Top features
            if 'top_features' in cf_data:
                for feature in cf_data['top_features']:
                    concerns.append({
                        'Type': 'Feature',
                        'Item': feature.get('feature', ''),
                        'Mentions': feature.get('mentions', 0),
                        'Avg Sentiment': f"{feature.get('avg_sentiment', 0):.3f}"
                    })

            if concerns:
                cf_df = pd.DataFrame(concerns)
                cf_df.to_excel(writer, sheet_name='Concerns & Features', index=False)

        # Sheet 7: Transition Analysis
        print("  ✅ Writing Transition Analysis sheet...")
        if 'transition' in data and isinstance(data['transition'], dict):
            # Convert transition data to readable format
            transition_info = []
            for key, value in data['transition'].items():
                if isinstance(value, (int, float, str)):
                    transition_info.append({'Field': key, 'Value': str(value)})
            if transition_info:
                transition_df = pd.DataFrame(transition_info)
                transition_df.to_excel(writer, sheet_name='Transition Analysis', index=False)

        # Sheet 8: Comparison
        print("  ✅ Writing Comparison sheet...")
        if 'comparison' in data and isinstance(data['comparison'], dict):
            if 'comparisons' in data['comparison']:
                comparison_df = pd.DataFrame(data['comparison']['comparisons'])
                comparison_df.to_excel(writer, sheet_name='Comparison', index=False)

        # Sheet 9: Data Info
        print("  ✅ Writing Data Info sheet...")
        if 'data_info' in data:
            info_rows = []
            for key, value in data['data_info'].items():
                info_rows.append({
                    'Field': key.replace('_', ' ').title(),
                    'Value': str(value)
                })
            info_df = pd.DataFrame(info_rows)
            info_df.to_excel(writer, sheet_name='Data Info', index=False)

    print("\n" + "="*80)
    print(f"✅ Excel file created successfully: {output_file}")
    print("="*80)

    return output_file

if __name__ == '__main__':
    json_to_excel()
