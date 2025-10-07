"""
Flask web application for ADR crawler
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from datetime import datetime
import threading
import json
import os

from database import Database
from crawlers import TwitterCrawler, BBCCrawler, RedditCrawler
from sentiment_analyzer import SentimentAnalyzer
from sentiment_analyzer_chinese import ChineseSentimentAnalyzer
from keyword_extractor import KeywordExtractor
from data_processor import DataProcessor
from concern_feature_analyzer import ConcernFeatureAnalyzer
from transition_analyzer import TransitionAnalyzer

app = Flask(__name__)
CORS(app)

db = Database()
analyzer = SentimentAnalyzer()
chinese_analyzer = ChineseSentimentAnalyzer()
extractor = KeywordExtractor()
processor = DataProcessor()
concern_analyzer = ConcernFeatureAnalyzer()
transition_analyzer = TransitionAnalyzer()

# Analysis results file path
ANALYSIS_RESULTS_FILE = 'analysis_results.json'

# Crawling status
crawl_status = {
    'is_running': False,
    'current_source': None,
    'progress': ''
}

# Analysis status
analysis_status = {
    'is_running': False,
    'progress': '',
    'last_run': None
}


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/analysis')
def analysis_dashboard():
    """Analysis dashboard page"""
    return render_template('analysis.html')


@app.route('/api/stats')
def get_stats():
    """Get database statistics"""
    stats = db.get_stats()
    return jsonify(stats)


@app.route('/api/date-ranges')
def get_date_ranges():
    """Get date ranges for all data sources"""
    ranges = db.get_date_ranges()
    return jsonify(ranges)


@app.route('/api/crawl', methods=['POST'])
def start_crawl():
    """Start crawling"""
    global crawl_status

    if crawl_status['is_running']:
        return jsonify({'error': 'Crawling already in progress'}), 400

    data = request.json
    crawl_type = data.get('crawl_type', 'robot')
    source = data.get('source', 'all')
    start_date = data.get('start_date')
    end_date = data.get('end_date')

    # Start crawling in background thread
    thread = threading.Thread(
        target=run_crawler,
        args=(crawl_type, source, start_date, end_date)
    )
    thread.daemon = True
    thread.start()

    return jsonify({
        'status': 'started',
        'crawl_type': crawl_type,
        'source': source,
        'start_date': start_date,
        'end_date': end_date
    })


@app.route('/api/crawl/status')
def crawl_status_endpoint():
    """Get crawling status"""
    return jsonify(crawl_status)


@app.route('/api/data/<source>')
def get_data(source):
    """Get crawled data"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))

    if source == 'twitter':
        data = db.get_all_twitter_posts(start_date, end_date)
    elif source == 'bbc':
        data = db.get_all_articles(start_date, end_date)
    elif source == 'reddit':
        data = db.get_all_reddit_posts(start_date, end_date)
    else:
        return jsonify({'error': 'Invalid source'}), 400

    # Pagination
    total = len(data)
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated_data = data[start_idx:end_idx]

    return jsonify({
        'data': paginated_data,
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page
    })


@app.route('/api/reddit/comments/<post_id>')
def get_reddit_comments(post_id):
    """Get comments for a Reddit post"""
    comments = db.get_reddit_comments(post_id)
    return jsonify({'comments': comments})


@app.route('/api/twitter/replies/<tweet_id>')
def get_twitter_replies(tweet_id):
    """Get replies for a Twitter post"""
    replies = db.get_twitter_replies(tweet_id)
    return jsonify({'replies': replies})


@app.route('/api/analysis/run', methods=['POST'])
def run_analysis():
    """Run all analysis and save results to file"""
    global analysis_status

    if analysis_status['is_running']:
        return jsonify({'error': 'Analysis already in progress'}), 400

    # Start analysis in background thread
    thread = threading.Thread(target=perform_analysis)
    thread.daemon = True
    thread.start()

    return jsonify({'status': 'started'})


@app.route('/api/analysis/status')
def get_analysis_status():
    """Get analysis status"""
    return jsonify(analysis_status)


@app.route('/api/analysis/summary')
def get_analysis_summary():
    """Get sentiment analysis summary from saved results"""
    results = load_analysis_results()
    if not results or 'summary' not in results:
        return jsonify({'error': 'No analysis results available. Please run analysis first.'}), 404
    return jsonify(results['summary'])


@app.route('/api/analysis/topics')
def get_topic_analysis():
    """Get topic-based sentiment analysis from saved results"""
    results = load_analysis_results()
    if not results or 'topics' not in results:
        return jsonify({'error': 'No analysis results available. Please run analysis first.'}), 404
    return jsonify(results['topics'])


@app.route('/api/analysis/keywords')
def get_keyword_analysis():
    """Get keyword analysis from saved results"""
    results = load_analysis_results()
    if not results or 'keywords' not in results:
        return jsonify({'error': 'No analysis results available. Please run analysis first.'}), 404
    return jsonify(results['keywords'])


@app.route('/api/analysis/filtering-stats')
def get_filtering_stats():
    """Get data filtering statistics from saved results"""
    results = load_analysis_results()
    if not results or 'filtering_stats' not in results:
        return jsonify({'error': 'No analysis results available. Please run analysis first.'}), 404
    return jsonify(results['filtering_stats'])


@app.route('/api/analysis/concerns-features')
def get_concerns_features():
    """Get concern and positive feature analysis from saved results"""
    results = load_analysis_results()
    if not results or 'concerns_features' not in results:
        return jsonify({'error': 'No analysis results available. Please run analysis first.'}), 404
    return jsonify(results['concerns_features'])


@app.route('/api/analysis/transition')
def get_transition_analysis():
    """Get human to robot/drone delivery transition analysis from saved results"""
    results = load_analysis_results()
    if not results or 'transition' not in results:
        return jsonify({'error': 'No analysis results available. Please run analysis first.'}), 404
    return jsonify(results['transition'])


@app.route('/api/analysis/comparison')
def get_comparison():
    """Get human vs robot delivery comparison from saved results"""
    results = load_analysis_results()
    if not results or 'comparison' not in results:
        return jsonify({'error': 'No analysis results available. Please run analysis first.'}), 404
    return jsonify(results['comparison'])


@app.route('/api/analysis/data-info')
def get_data_info():
    """Get data information (categories, counts, filtering stats)"""
    results = load_analysis_results()
    if not results or 'data_info' not in results:
        return jsonify({'error': 'No analysis results available. Please run analysis first.'}), 404
    return jsonify(results['data_info'])


@app.route('/api/analysis/weibo')
def get_weibo_analysis():
    """Get Weibo (Chinese) sentiment analysis"""
    try:
        # Get sentiment data from database
        conn = db.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT sentiment, COUNT(*) as count, AVG(vader_score) as avg_score
            FROM sentiment_analysis
            WHERE source_type = 'weibo'
            GROUP BY sentiment
        """)
        sentiment_results = cursor.fetchall()

        # Get total count
        cursor.execute("SELECT COUNT(*) FROM sentiment_analysis WHERE source_type = 'weibo'")
        total = cursor.fetchone()[0]

        # Get top positive and negative posts
        cursor.execute("""
            SELECT sa.sentiment, sa.content_preview, sa.vader_score, sa.confidence,
                   wp.likes, wp.reposts, wp.comments, wp.keywords, wp.posted_date
            FROM sentiment_analysis sa
            JOIN weibo_posts wp ON sa.source_id = wp.weibo_id
            WHERE sa.source_type = 'weibo' AND sa.sentiment = 'positive'
            ORDER BY wp.likes + wp.reposts DESC
            LIMIT 5
        """)
        top_positive = cursor.fetchall()

        cursor.execute("""
            SELECT sa.sentiment, sa.content_preview, sa.vader_score, sa.confidence,
                   wp.likes, wp.reposts, wp.comments, wp.keywords, wp.posted_date
            FROM sentiment_analysis sa
            JOIN weibo_posts wp ON sa.source_id = wp.weibo_id
            WHERE sa.source_type = 'weibo' AND sa.sentiment = 'negative'
            ORDER BY wp.likes + wp.reposts DESC
            LIMIT 5
        """)
        top_negative = cursor.fetchall()

        # Get keyword distribution
        cursor.execute("""
            SELECT keywords, COUNT(*) as count
            FROM weibo_posts
            WHERE weibo_id IN (SELECT source_id FROM sentiment_analysis WHERE source_type = 'weibo')
            GROUP BY keywords
            ORDER BY count DESC
        """)
        keywords = cursor.fetchall()

        conn.close()

        # Process sentiment results
        sentiment_dict = {}
        for row in sentiment_results:
            sentiment_dict[row[0]] = {
                'count': row[1],
                'avg_score': row[2]
            }

        # Calculate percentages
        positive = sentiment_dict.get('positive', {'count': 0, 'avg_score': 0})
        negative = sentiment_dict.get('negative', {'count': 0, 'avg_score': 0})
        neutral = sentiment_dict.get('neutral', {'count': 0, 'avg_score': 0})

        return jsonify({
            'total': total,
            'positive': positive['count'],
            'negative': negative['count'],
            'neutral': neutral['count'],
            'positive_pct': (positive['count'] / total * 100) if total > 0 else 0,
            'negative_pct': (negative['count'] / total * 100) if total > 0 else 0,
            'neutral_pct': (neutral['count'] / total * 100) if total > 0 else 0,
            'avg_positive_score': positive['avg_score'],
            'avg_negative_score': negative['avg_score'],
            'avg_neutral_score': neutral['avg_score'],
            'top_positive': [
                {
                    'content': row[1][:100],
                    'score': row[2],
                    'confidence': row[3],
                    'likes': row[4],
                    'reposts': row[5],
                    'comments': row[6],
                    'keyword': row[7],
                    'date': row[8]
                }
                for row in top_positive
            ],
            'top_negative': [
                {
                    'content': row[1][:100],
                    'score': row[2],
                    'confidence': row[3],
                    'likes': row[4],
                    'reposts': row[5],
                    'comments': row[6],
                    'keyword': row[7],
                    'date': row[8]
                }
                for row in top_negative
            ],
            'keywords': [{'keyword': row[0], 'count': row[1]} for row in keywords],
            'method': 'SnowNLP (Chinese)'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


def load_analysis_results():
    """Load analysis results from JSON file"""
    if not os.path.exists(ANALYSIS_RESULTS_FILE):
        return None

    try:
        with open(ANALYSIS_RESULTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading analysis results: {e}")
        return None


def save_analysis_results(results):
    """Save analysis results to JSON file"""
    try:
        with open(ANALYSIS_RESULTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Error saving analysis results: {e}")
        return False


def perform_analysis():
    """Perform all analysis and save results"""
    global analysis_status

    analysis_status['is_running'] = True
    analysis_status['progress'] = 'Starting analysis...'

    try:
        results = {}

        # 1. Sentiment Analysis Summary
        analysis_status['progress'] = 'Analyzing sentiment...'
        summary = analyzer.get_sentiment_summary()

        # Calculate overall
        all_items = []
        for key in ['twitter_posts', 'twitter_replies', 'reddit_posts', 'reddit_comments']:
            stats = summary[key]
            all_items.extend([{'sentiment': 'positive'}] * stats['positive'])
            all_items.extend([{'sentiment': 'negative'}] * stats['negative'])
            all_items.extend([{'sentiment': 'neutral'}] * stats['neutral'])

        total = len(all_items)
        positive = sum(1 for x in all_items if x['sentiment'] == 'positive')
        negative = sum(1 for x in all_items if x['sentiment'] == 'negative')
        neutral = sum(1 for x in all_items if x['sentiment'] == 'neutral')

        results['summary'] = {
            'overall': {
                'total': total,
                'positive': positive,
                'negative': negative,
                'neutral': neutral,
                'positive_pct': positive / total * 100 if total > 0 else 0,
                'negative_pct': negative / total * 100 if total > 0 else 0,
                'neutral_pct': neutral / total * 100 if total > 0 else 0
            },
            'twitter_posts': summary['twitter_posts'],
            'twitter_replies': summary['twitter_replies'],
            'reddit_posts': summary['reddit_posts'],
            'reddit_comments': summary['reddit_comments']
        }

        # 2. Topic Analysis
        analysis_status['progress'] = 'Analyzing topics...'
        results['topics'] = extractor.get_sentiment_by_topic()

        # 3. Keyword Analysis
        analysis_status['progress'] = 'Analyzing keywords...'
        twitter_keywords = extractor.analyze_twitter_posts()
        reddit_keywords = extractor.analyze_reddit_posts()
        results['keywords'] = {
            'twitter': {
                'keywords': twitter_keywords['top_keywords'][:20],
                'topics': twitter_keywords['topic_distribution']
            },
            'reddit': {
                'keywords': reddit_keywords['top_keywords'][:20],
                'topics': reddit_keywords['topic_distribution']
            }
        }

        # 4. Filtering Stats
        analysis_status['progress'] = 'Calculating filtering statistics...'
        results['filtering_stats'] = processor.get_stats()

        # 5. Concerns and Features
        analysis_status['progress'] = 'Analyzing concerns and features...'
        results['concerns_features'] = concern_analyzer.get_summary()

        # 6. Transition Analysis
        analysis_status['progress'] = 'Analyzing transition insights...'
        results['transition'] = transition_analyzer.get_transition_insights()

        # 7. Comparison
        analysis_status['progress'] = 'Creating comparison summary...'
        results['comparison'] = transition_analyzer.get_comparison_summary()

        # 8. Data Info
        analysis_status['progress'] = 'Collecting data information...'
        conn = db.get_connection()
        cursor = conn.cursor()

        # Get total counts (all data)
        cursor.execute("SELECT COUNT(*) FROM twitter_posts")
        total_twitter_posts = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM twitter_replies")
        total_twitter_replies = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reddit_posts")
        total_reddit_posts = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reddit_comments")
        total_reddit_comments = cursor.fetchone()[0]

        # Get category counts
        cursor.execute("SELECT data_category, COUNT(*) FROM twitter_posts GROUP BY data_category")
        twitter_posts_by_category = dict(cursor.fetchall())

        cursor.execute("SELECT data_category, COUNT(*) FROM twitter_replies GROUP BY data_category")
        twitter_replies_by_category = dict(cursor.fetchall())

        cursor.execute("SELECT data_category, COUNT(*) FROM reddit_posts GROUP BY data_category")
        reddit_posts_by_category = dict(cursor.fetchall())

        cursor.execute("SELECT data_category, COUNT(*) FROM reddit_comments GROUP BY data_category")
        reddit_comments_by_category = dict(cursor.fetchall())

        conn.close()

        # Calculate totals
        robot_filtered_total = (
            twitter_posts_by_category.get('robot_delivery_filtered', 0) +
            twitter_replies_by_category.get('robot_delivery_filtered', 0) +
            reddit_posts_by_category.get('robot_delivery_filtered', 0) +
            reddit_comments_by_category.get('robot_delivery_filtered', 0)
        )

        human_filtered_total = (
            twitter_posts_by_category.get('human_delivery_issues_filtered', 0) +
            twitter_replies_by_category.get('human_delivery_issues_filtered', 0) +
            reddit_posts_by_category.get('human_delivery_issues_filtered', 0) +
            reddit_comments_by_category.get('human_delivery_issues_filtered', 0)
        )

        robot_raw_total = (
            twitter_posts_by_category.get('robot_delivery', 0) +
            twitter_replies_by_category.get('robot_delivery', 0) +
            reddit_posts_by_category.get('robot_delivery', 0) +
            reddit_comments_by_category.get('robot_delivery', 0)
        )

        human_raw_total = (
            twitter_posts_by_category.get('human_delivery_issues', 0) +
            twitter_replies_by_category.get('human_delivery_issues', 0) +
            reddit_posts_by_category.get('human_delivery_issues', 0) +
            reddit_comments_by_category.get('human_delivery_issues', 0)
        )

        # Calculate total collected data
        total_collected = total_twitter_posts + total_twitter_replies + total_reddit_posts + total_reddit_comments

        results['data_info'] = {
            'robot_delivery_filtered': {
                'total': robot_filtered_total,
                'twitter_posts': twitter_posts_by_category.get('robot_delivery_filtered', 0),
                'twitter_replies': twitter_replies_by_category.get('robot_delivery_filtered', 0),
                'reddit_posts': reddit_posts_by_category.get('robot_delivery_filtered', 0),
                'reddit_comments': reddit_comments_by_category.get('robot_delivery_filtered', 0)
            },
            'human_delivery_issues_filtered': {
                'total': human_filtered_total,
                'twitter_posts': twitter_posts_by_category.get('human_delivery_issues_filtered', 0),
                'twitter_replies': twitter_replies_by_category.get('human_delivery_issues_filtered', 0),
                'reddit_posts': reddit_posts_by_category.get('human_delivery_issues_filtered', 0),
                'reddit_comments': reddit_comments_by_category.get('human_delivery_issues_filtered', 0)
            },
            'robot_delivery': {
                'total': robot_raw_total,
            },
            'human_delivery_issues': {
                'total': human_raw_total,
            },
            'total_collected': total_collected,
            'total_by_platform': {
                'twitter_posts': total_twitter_posts,
                'twitter_replies': total_twitter_replies,
                'reddit_posts': total_reddit_posts,
                'reddit_comments': total_reddit_comments
            },
            'filtering_rate': {
                'robot': (robot_filtered_total / robot_raw_total * 100) if robot_raw_total > 0 else 0,
                'human': (human_filtered_total / human_raw_total * 100) if human_raw_total > 0 else 0
            }
        }

        # Save results
        analysis_status['progress'] = 'Saving results...'
        save_analysis_results(results)

        analysis_status['progress'] = 'Completed'
        analysis_status['last_run'] = datetime.now().isoformat()

    except Exception as e:
        analysis_status['progress'] = f'Error: {str(e)}'
        print(f"Analysis error: {e}")

    finally:
        analysis_status['is_running'] = False


def run_crawler(crawl_type, source, start_date, end_date):
    """Run crawler in background"""
    global crawl_status
    from config import SEARCH_KEYWORDS, HUMAN_DELIVERY_KEYWORDS

    crawl_status['is_running'] = True
    crawl_status['current_source'] = source
    crawl_status['progress'] = 'Starting...'

    # Select keywords and data_category based on crawl type
    if crawl_type == 'robot':
        keywords = SEARCH_KEYWORDS
        data_category = 'robot_delivery'
    else:
        keywords = HUMAN_DELIVERY_KEYWORDS
        data_category = 'human_delivery_issues'

    try:
        if source == 'twitter' or source == 'all':
            crawl_status['current_source'] = 'twitter'
            crawl_status['progress'] = 'Crawling Twitter...'
            twitter = TwitterCrawler()
            twitter.crawl(keywords=keywords, start_date=start_date, end_date=end_date, data_category=data_category)

        if source == 'bbc' or source == 'all':
            crawl_status['current_source'] = 'bbc'
            crawl_status['progress'] = 'Crawling BBC...'
            bbc = BBCCrawler()
            bbc.crawl()

        if source == 'reddit' or source == 'all':
            crawl_status['current_source'] = 'reddit'
            crawl_status['progress'] = 'Crawling Reddit...'
            reddit = RedditCrawler()
            reddit.crawl(keywords=keywords, start_date=start_date, end_date=end_date, data_category=data_category)

        crawl_status['progress'] = 'Completed'

    except Exception as e:
        crawl_status['progress'] = f'Error: {str(e)}'

    finally:
        crawl_status['is_running'] = False
        crawl_status['current_source'] = None


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
