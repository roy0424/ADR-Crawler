"""
Analyzes the transition from human delivery to robot/drone delivery
Focuses on problems with human delivery and advantages of automated delivery
"""
from database import Database
from typing import Dict, List
import re


class TransitionAnalyzer:
    def __init__(self):
        self.db = Database()

        # Keywords that indicate human delivery context
        self.human_delivery_indicators = [
            'driver', 'courier', 'delivery person', 'delivery guy', 'delivery worker',
            'uber eats', 'doordash', 'deliveroo', 'grubhub', 'postmates',
            'human delivery', 'manual delivery', 'traditional delivery',
            'gig worker', 'gig economy', 'delivery job'
        ]

        # Keywords that indicate robot/drone context
        self.robot_indicators = [
            'robot', 'drone', 'autonomous', 'self-driving', 'automated',
            'starship', 'nuro', 'ottobot', 'serve robotics', 'doordash dot',
            'delivery robot', 'delivery drone', 'sidewalk robot'
        ]

        # Problems with human delivery (must have human context)
        self.human_delivery_issues = {
            'labor_cost': ['tip', 'tipping', 'wage', 'salary', 'minimum wage', 'labor cost', 'expensive driver', 'delivery fee'],
            'safety_concerns': ['driver accident', 'delivery driver crash', 'reckless driver', 'traffic violation'],
            'inconsistency': ['driver late', 'driver delayed', 'driver slow', 'unreliable driver'],
            'job_quality': ['gig worker', 'low pay', 'no benefits', 'exploitation', 'driver shortage', 'hard to hire'],
            'availability': ['driver not available', 'no drivers', 'driver shortage', 'limited delivery hours']
        }

        # Advantages of robot/drone delivery
        self.robot_advantages = {
            'cost_efficiency': ['cheaper', 'cost-effective', 'save money', 'reduce cost', 'economical', 'profitable', 'roi'],
            'safety': ['safer', 'no accidents', 'collision avoidance', 'safe', 'reduce accidents'],
            'reliability': ['24/7', 'consistent', 'reliable', 'predictable', 'always available', 'on time'],
            'efficiency': ['faster', 'efficient', 'optimize', 'streamline', 'automated', 'autonomous'],
            'scalability': ['scale', 'expand', 'fleet', 'coverage', 'network']
        }

        # Transition drivers (why companies are switching)
        self.transition_drivers = {
            'labor_shortage': ['driver shortage', 'hard to hire', 'can\'t find drivers', 'labor shortage', 'workforce shortage'],
            'cost_pressure': ['reduce costs', 'cut costs', 'margins', 'profit pressure', 'competition'],
            'technology_ready': ['mature technology', 'proven', 'ready', 'commercialized', 'viable'],
            'customer_demand': ['customers want', 'demand', 'expectation', 'fast delivery', 'contactless']
        }

    def has_context(self, content: str, context_keywords: List[str]) -> bool:
        """Check if content has specific context (human or robot)"""
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in context_keywords)

    def analyze_human_issues(self, content: str) -> Dict[str, bool]:
        """Analyze human delivery issues (must have human context OR comparison context)"""
        content_lower = content.lower()

        # Must mention human delivery context
        has_human = self.has_context(content, self.human_delivery_indicators)

        # Check if it's comparing robot vs human
        has_robot = self.has_context(content, self.robot_indicators)
        is_comparison = has_human and has_robot

        results = {}

        # Count if it's about human delivery OR comparing robot vs human
        if has_human or is_comparison:
            for category, keywords in self.human_delivery_issues.items():
                results[category] = any(keyword in content_lower for keyword in keywords)
        else:
            for category in self.human_delivery_issues.keys():
                results[category] = False

        return results

    def analyze_robot_advantages(self, content: str) -> Dict[str, bool]:
        """Analyze robot delivery advantages (must have robot context)"""
        content_lower = content.lower()

        # Must mention robot/autonomous delivery
        has_robot = self.has_context(content, self.robot_indicators)

        results = {}

        if has_robot:
            for category, keywords in self.robot_advantages.items():
                results[category] = any(keyword in content_lower for keyword in keywords)
        else:
            for category in self.robot_advantages.keys():
                results[category] = False

        return results

    def analyze_transition_drivers(self, content: str) -> Dict[str, bool]:
        """Analyze why companies are transitioning"""
        content_lower = content.lower()
        results = {}

        for category, keywords in self.transition_drivers.items():
            results[category] = any(keyword in content_lower for keyword in keywords)

        return results

    def get_transition_insights(self) -> Dict:
        """Get comprehensive transition analysis using filtered categories"""

        # Get posts and comments from both filtered categories
        conn = self.db.get_connection()
        conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
        cursor = conn.cursor()

        # Get Twitter posts from both filtered categories
        cursor.execute('''
            SELECT * FROM twitter_posts
            WHERE data_category IN ('robot_delivery_filtered', 'human_delivery_issues_filtered')
        ''')
        twitter_posts = cursor.fetchall()

        # Get Reddit posts from both filtered categories
        cursor.execute('''
            SELECT * FROM reddit_posts
            WHERE data_category IN ('robot_delivery_filtered', 'human_delivery_issues_filtered')
        ''')
        reddit_posts = cursor.fetchall()

        # Get Twitter replies from both filtered categories
        cursor.execute('''
            SELECT * FROM twitter_replies
            WHERE data_category IN ('robot_delivery_filtered', 'human_delivery_issues_filtered')
        ''')
        twitter_replies = cursor.fetchall()

        # Get Reddit comments from both filtered categories
        cursor.execute('''
            SELECT * FROM reddit_comments
            WHERE data_category IN ('robot_delivery_filtered', 'human_delivery_issues_filtered')
        ''')
        reddit_comments = cursor.fetchall()

        conn.close()

        all_content = []

        # Combine all content with source tracking
        for post in twitter_posts:
            all_content.append({
                'source': 'twitter_post',
                'content': post['content'],
                'url': post.get('url', ''),
                'posted_date': post.get('posted_date', '')
            })

        for reply in twitter_replies:
            all_content.append({
                'source': 'twitter_reply',
                'content': reply['content'],
                'url': '',
                'posted_date': reply.get('posted_date', '')
            })

        for post in reddit_posts:
            all_content.append({
                'source': 'reddit_post',
                'content': f"{post['title']} {post.get('content', '')}",
                'url': post.get('url', ''),
                'subreddit': post.get('subreddit', ''),
                'posted_date': post.get('posted_date', '')
            })

        for comment in reddit_comments:
            all_content.append({
                'source': 'reddit_comment',
                'content': comment['content'],
                'url': '',
                'posted_date': comment.get('posted_date', '')
            })

        # Analyze each content
        human_issues_found = {category: [] for category in self.human_delivery_issues.keys()}
        robot_advantages_found = {category: [] for category in self.robot_advantages.keys()}
        transition_drivers_found = {category: [] for category in self.transition_drivers.keys()}

        for item in all_content:
            content = item['content']

            # Check for human delivery issues (only if human context, not robot)
            issues = self.analyze_human_issues(content)
            for category, found in issues.items():
                if found:
                    human_issues_found[category].append({
                        'source': item['source'],
                        'text': content[:200] if len(content) > 200 else content,
                        'url': item.get('url', ''),
                        'date': item.get('posted_date', '')
                    })

            # Check for robot advantages (only if robot context)
            advantages = self.analyze_robot_advantages(content)
            for category, found in advantages.items():
                if found:
                    robot_advantages_found[category].append({
                        'source': item['source'],
                        'text': content[:200] if len(content) > 200 else content,
                        'url': item.get('url', ''),
                        'date': item.get('posted_date', '')
                    })

            # Check for transition drivers
            drivers = self.analyze_transition_drivers(content)
            for category, found in drivers.items():
                if found:
                    transition_drivers_found[category].append({
                        'source': item['source'],
                        'text': content[:200] if len(content) > 200 else content,
                        'url': item.get('url', ''),
                        'date': item.get('posted_date', '')
                    })

        # Calculate statistics
        human_issues_stats = {}
        for category, items in human_issues_found.items():
            human_issues_stats[category] = {
                'count': len(items),
                'percentage': (len(items) / len(all_content) * 100) if all_content else 0,
                'examples': items  # ALL examples, not just top 3
            }

        robot_advantages_stats = {}
        for category, items in robot_advantages_found.items():
            robot_advantages_stats[category] = {
                'count': len(items),
                'percentage': (len(items) / len(all_content) * 100) if all_content else 0,
                'examples': items  # ALL examples
            }

        transition_drivers_stats = {}
        for category, items in transition_drivers_found.items():
            transition_drivers_stats[category] = {
                'count': len(items),
                'percentage': (len(items) / len(all_content) * 100) if all_content else 0,
                'examples': items  # ALL examples
            }

        return {
            'total_analyzed': len(all_content),
            'human_delivery_issues': {
                'total_mentions': sum(len(items) for items in human_issues_found.values()),
                'categories': human_issues_stats
            },
            'robot_advantages': {
                'total_mentions': sum(len(items) for items in robot_advantages_found.values()),
                'categories': robot_advantages_stats
            },
            'transition_drivers': {
                'total_mentions': sum(len(items) for items in transition_drivers_found.values()),
                'categories': transition_drivers_stats
            }
        }

    def get_comparison_summary(self) -> Dict:
        """Get a summary comparing human vs robot delivery mentions with detailed problem-solution mapping"""
        insights = self.get_transition_insights()

        human_issues = insights['human_delivery_issues']['categories']
        robot_advantages = insights['robot_advantages']['categories']

        # Create detailed problem-solution pairs
        comparisons = [
            {
                'aspect': '💰 비용 (Cost)',
                'human_problem': {
                    'title': '높은 인건비 & 팁 문화',
                    'description': '배달 기사의 임금, 팁, 배달비 등으로 인한 높은 비용',
                    'data': human_issues.get('labor_cost', {}),
                    'key_issues': [
                        '시간당 임금 + 팁 필요',
                        '배달비 부담',
                        '피크 시간 인력 부족으로 추가 비용'
                    ]
                },
                'robot_solution': {
                    'title': '비용 효율적 운영',
                    'description': '초기 투자 후 낮은 운영비, 무인 운영으로 인건비 절감',
                    'data': robot_advantages.get('cost_efficiency', {}),
                    'key_benefits': [
                        '인건비 불필요',
                        '24/7 운영 가능',
                        '규모의 경제 달성 용이'
                    ]
                }
            },
            {
                'aspect': '🛡️ 안전 (Safety)',
                'human_problem': {
                    'title': '교통사고 & 안전 위험',
                    'description': '배달 시간 압박으로 인한 교통 위반 및 사고',
                    'data': human_issues.get('safety_concerns', {}),
                    'key_issues': [
                        '빠른 배달 압박으로 위험 운전',
                        '교통 사고 위험',
                        '악천후 시 안전 문제'
                    ]
                },
                'robot_solution': {
                    'title': '안전한 자율 주행',
                    'description': 'AI 기반 충돌 회피, 교통 법규 준수',
                    'data': robot_advantages.get('safety', {}),
                    'key_benefits': [
                        '센서 기반 장애물 회피',
                        '교통 법규 자동 준수',
                        '날씨 영향 최소화'
                    ]
                }
            },
            {
                'aspect': '🎯 신뢰성 (Reliability)',
                'human_problem': {
                    'title': '배달 지연 & 불일치',
                    'description': '배달 기사의 가용성, 교통 상황에 따른 지연',
                    'data': human_issues.get('inconsistency', {}),
                    'key_issues': [
                        '배달 시간 예측 어려움',
                        '기사 부족 시 지연',
                        '개인 편차에 따른 서비스 품질 차이'
                    ]
                },
                'robot_solution': {
                    'title': '일관된 서비스 제공',
                    'description': '24시간 운영, 예측 가능한 배달 시간',
                    'data': robot_advantages.get('reliability', {}),
                    'key_benefits': [
                        '24/7 중단 없는 운영',
                        '일관된 서비스 품질',
                        '정확한 배달 시간 예측'
                    ]
                }
            },
            {
                'aspect': '⚡ 효율성 (Efficiency)',
                'human_problem': {
                    'title': '제한된 처리량',
                    'description': '한 명의 기사가 한 번에 처리 가능한 배달 건수 제한',
                    'data': human_issues.get('availability', {}),
                    'key_issues': [
                        '피크 시간 처리 능력 부족',
                        '근무 시간 제한',
                        '휴식 시간 필요'
                    ]
                },
                'robot_solution': {
                    'title': '최적화된 자동 배달',
                    'description': 'AI 경로 최적화, 동시 다중 배달, 무휴 운영',
                    'data': robot_advantages.get('efficiency', {}),
                    'key_benefits': [
                        'AI 경로 최적화',
                        '동시 다중 배달',
                        '휴식 없이 연속 운영'
                    ]
                }
            },
            {
                'aspect': '👥 일자리 품질 (Job Quality)',
                'human_problem': {
                    'title': 'Gig Worker 처우 문제',
                    'description': '낮은 임금, 복지 부족, 불안정한 일자리',
                    'data': human_issues.get('job_quality', {}),
                    'key_issues': [
                        '복지 혜택 없음',
                        '불안정한 소득',
                        '높은 이직률'
                    ]
                },
                'robot_solution': {
                    'title': '확장 가능한 인프라',
                    'description': '로봇 인프라 관리로 새로운 일자리 창출 (유지보수, 관리)',
                    'data': robot_advantages.get('scalability', {}),
                    'key_benefits': [
                        '기술직 일자리 창출',
                        '더 나은 근무 환경',
                        '안정적인 고용'
                    ]
                }
            }
        ]

        return {
            'comparisons': comparisons,
            'summary': {
                'total_human_issues': insights['human_delivery_issues']['total_mentions'],
                'total_robot_advantages': insights['robot_advantages']['total_mentions'],
                'total_transition_drivers': insights['transition_drivers']['total_mentions']
            }
        }


if __name__ == '__main__':
    analyzer = TransitionAnalyzer()

    print("=== Transition from Human to Robot/Drone Delivery Analysis ===\n")

    insights = analyzer.get_transition_insights()

    print(f"Total content analyzed: {insights['total_analyzed']}\n")

    print("=== Human Delivery Issues ===")
    print(f"Total mentions: {insights['human_delivery_issues']['total_mentions']}\n")
    for category, stats in insights['human_delivery_issues']['categories'].items():
        if stats['count'] > 0:
            print(f"{category}: {stats['count']} mentions ({stats['percentage']:.1f}%)")
            for ex in stats['examples'][:2]:
                print(f"  - [{ex['source']}] {ex['text'][:100]}...")
            print()

    print("\n=== Robot/Drone Delivery Advantages ===")
    print(f"Total mentions: {insights['robot_advantages']['total_mentions']}\n")
    for category, stats in insights['robot_advantages']['categories'].items():
        if stats['count'] > 0:
            print(f"{category}: {stats['count']} mentions ({stats['percentage']:.1f}%)")
            for ex in stats['examples'][:2]:
                print(f"  - [{ex['source']}] {ex['text'][:100]}...")
            print()

    print("\n=== Transition Drivers ===")
    print(f"Total mentions: {insights['transition_drivers']['total_mentions']}\n")
    for category, stats in insights['transition_drivers']['categories'].items():
        if stats['count'] > 0:
            print(f"{category}: {stats['count']} mentions ({stats['percentage']:.1f}%)")
            for ex in stats['examples'][:2]:
                print(f"  - [{ex['source']}] {ex['text'][:100]}...")
            print()

    print("\n=== Comparison Summary ===")
    comparison = analyzer.get_comparison_summary()
    for comp in comparison['comparisons']:
        print(f"\n{comp['aspect']}:")
        print(f"  📛 {comp['human_problem']['title']}")
        print(f"     {comp['human_problem']['data'].get('count', 0)} mentions ({comp['human_problem']['data'].get('percentage', 0):.1f}%)")
        print(f"  💡 {comp['robot_solution']['title']}")
        print(f"     {comp['robot_solution']['data'].get('count', 0)} mentions ({comp['robot_solution']['data'].get('percentage', 0):.1f}%)")
