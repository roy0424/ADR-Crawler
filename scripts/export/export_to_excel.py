"""
Export analysis results to Excel file
Creates comprehensive Excel workbook with multiple sheets
"""
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from sentiment_analyzer import SentimentAnalyzer
from sentiment_analyzer_chinese import ChineseSentimentAnalyzer
from keyword_extractor import KeywordExtractor
from data_processor import DataProcessor
from concern_feature_analyzer import ConcernFeatureAnalyzer
from transition_analyzer import TransitionAnalyzer


class ExcelExporter:
    """Export analysis results to Excel"""

    def __init__(self):
        self.analyzer = SentimentAnalyzer()
        self.chinese_analyzer = ChineseSentimentAnalyzer()
        self.extractor = KeywordExtractor()
        self.processor = DataProcessor()
        self.concern_analyzer = ConcernFeatureAnalyzer()
        self.transition_analyzer = TransitionAnalyzer()

        # Styles
        self.header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        self.header_font = Font(bold=True, color="FFFFFF", size=12)
        self.positive_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        self.negative_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
        self.neutral_fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
        self.problem_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
        self.solution_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        self.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def export_all(self, filename: str = None):
        """Export all analysis results to Excel"""
        if not filename:
            filename = f"ADR_Analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        print(f"\n📊 Exporting analysis to Excel: {filename}")
        print("=" * 80)

        wb = Workbook()

        # Remove default sheet
        wb.remove(wb.active)

        # Create sheets
        print("Creating summary sheet...")
        self._create_summary_sheet(wb)
        print("Creating Weibo sheet...")
        self._create_weibo_sheet(wb)
        print("Creating transition comparison sheet...")
        self._create_transition_comparison_sheet(wb)
        print("Creating human delivery issues sheet...")
        self._create_human_delivery_issues_sheet(wb)
        print("Creating robot delivery advantages sheet...")
        self._create_robot_delivery_advantages_sheet(wb)
        print("Creating transition drivers sheet...")
        self._create_transition_drivers_sheet(wb)
        print("Creating platform sheet...")
        self._create_platform_sheet(wb)
        print("Creating topic sheet...")
        self._create_topic_sheet(wb)
        print("Creating keywords sheet...")
        self._create_keywords_sheet(wb)
        print("Creating concerns sheet...")
        self._create_concerns_sheet(wb)
        print("Creating features sheet...")
        self._create_features_sheet(wb)
        print("Creating raw data sheet...")
        self._create_raw_data_sheet(wb)
        print("Creating sentiment distribution sheet...")
        self._create_sentiment_distribution_sheet(wb)
        print("Creating filtering sheet...")
        self._create_filtering_sheet(wb)

        # Save
        wb.save(filename)
        print(f"\n✅ Excel file saved: {filename}")
        print("=" * 80)

        return filename

    def _create_summary_sheet(self, wb):
        """Overall summary sheet"""
        ws = wb.create_sheet("📊 전체 요약")

        # Title
        ws['A1'] = "배달로봇 감성 분석 - 전체 요약"
        ws['A1'].font = Font(bold=True, size=16)
        ws['A2'] = f"생성일: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

        summary = self.analyzer.get_sentiment_summary()

        # Overall stats
        row = 4
        ws[f'A{row}'] = "전체 감성 분포"
        ws[f'A{row}'].font = self.header_font
        ws[f'A{row}'].fill = self.header_fill

        row += 1
        headers = ['구분', '총 개수', '긍정', '부정', '중립', '긍정%', '부정%', '중립%']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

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

        row += 1
        data = [
            '전체',
            total,
            positive,
            negative,
            neutral,
            f"{positive/total*100:.1f}%" if total > 0 else "0%",
            f"{negative/total*100:.1f}%" if total > 0 else "0%",
            f"{neutral/total*100:.1f}%" if total > 0 else "0%"
        ]
        for col, value in enumerate(data, 1):
            cell = ws.cell(row, col, value)
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        # Platform breakdown
        row += 2
        ws[f'A{row}'] = "플랫폼별 상세"
        ws[f'A{row}'].font = self.header_font
        ws[f'A{row}'].fill = self.header_fill

        platforms = [
            ('Twitter 게시글', 'twitter_posts'),
            ('Twitter 댓글', 'twitter_replies'),
            ('Reddit 게시글', 'reddit_posts'),
            ('Reddit 댓글', 'reddit_comments')
        ]

        row += 1
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        for name, key in platforms:
            stats = summary[key]
            row += 1
            data = [
                name,
                stats['total'],
                stats['positive'],
                stats['negative'],
                stats['neutral'],
                f"{stats['positive_pct']:.1f}%",
                f"{stats['negative_pct']:.1f}%",
                f"{stats['neutral_pct']:.1f}%"
            ]
            for col, value in enumerate(data, 1):
                cell = ws.cell(row, col, value)
                cell.border = self.border
                cell.alignment = Alignment(horizontal='center')

        # Auto-width
        for col in range(1, 9):
            ws.column_dimensions[get_column_letter(col)].width = 15

    def _create_weibo_sheet(self, wb):
        """Weibo (Chinese) sentiment analysis sheet"""
        ws = wb.create_sheet("🇨🇳 웨이보 (중국)")

        ws['A1'] = "웨이보 감성 분석 (중국 시장)"
        ws['A1'].font = Font(bold=True, size=16, color="C0392B")
        ws['A2'] = "SnowNLP 중국어 감성 분석 라이브러리 사용"
        ws['A2'].font = Font(italic=True, size=10)

        # Get Weibo summary from database (fast)
        try:
            weibo_summary = self.chinese_analyzer.get_sentiment_summary_from_db()
        except Exception as e:
            ws['A4'] = f"웨이보 데이터 없음: {e}"
            return

        # Overall stats
        row = 4
        ws[f'A{row}'] = "전체 감성 분포"
        ws[f'A{row}'].font = self.header_font
        ws[f'A{row}'].fill = PatternFill(start_color="E74C3C", end_color="E74C3C", fill_type="solid")

        row += 1
        headers = ['총 개수', '긍정', '부정', '중립', '긍정%', '부정%', '중립%', '평균 점수']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = PatternFill(start_color="E74C3C", end_color="E74C3C", fill_type="solid")
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        row += 1
        data = [
            weibo_summary['total'],
            weibo_summary['positive'],
            weibo_summary['negative'],
            weibo_summary['neutral'],
            f"{weibo_summary['positive_pct']:.1f}%",
            f"{weibo_summary['negative_pct']:.1f}%",
            f"{weibo_summary['neutral_pct']:.1f}%",
            f"{weibo_summary['avg_score']:.3f}"
        ]
        for col, value in enumerate(data, 1):
            cell = ws.cell(row, col, value)
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        # All positive posts
        row += 3
        all_positive = self.chinese_analyzer.get_top_posts_by_sentiment_from_db('positive', limit=999999)
        ws[f'A{row}'] = f"💚 긍정 포스트 전체 ({len(all_positive)}개)"
        ws[f'A{row}'].font = Font(bold=True, size=12, color="27AE60")

        row += 1
        headers = ['#', '중국어 원문', '영어 번역', '점수', '신뢰도', '좋아요', '리트윗', '댓글', '키워드']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.positive_fill
            cell.border = self.border

        for i, post in enumerate(all_positive, 1):
            row += 1
            content = post['content'][:150] + "..." if len(post['content']) > 150 else post['content']
            translation = post.get('translated_content', '') or '[번역 필요]'
            if translation and translation != '[번역 필요]' and len(translation) > 150:
                translation = translation[:150] + "..."

            data = [
                i,
                content,
                translation,
                f"{post['score']:.2f}",
                f"{post['confidence']:.2f}",
                post['likes'],
                post['reposts'],
                post['comments'],
                post['keywords']
            ]
            for col, value in enumerate(data, 1):
                cell = ws.cell(row, col, value)
                cell.border = self.border
                if col in [2, 3]:  # Content and translation columns
                    cell.alignment = Alignment(wrap_text=True)

        # All neutral posts
        row += 3
        all_neutral = self.chinese_analyzer.get_top_posts_by_sentiment_from_db('neutral', limit=999999)
        ws[f'A{row}'] = f"😐 중립 포스트 전체 ({len(all_neutral)}개)"
        ws[f'A{row}'].font = Font(bold=True, size=12, color="7F8C8D")

        row += 1
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.neutral_fill
            cell.border = self.border

        for i, post in enumerate(all_neutral, 1):
            row += 1
            content = post['content'][:150] + "..." if len(post['content']) > 150 else post['content']
            translation = post.get('translated_content', '') or '[번역 필요]'
            if translation and translation != '[번역 필요]' and len(translation) > 150:
                translation = translation[:150] + "..."

            data = [
                i,
                content,
                translation,
                f"{post['score']:.2f}",
                f"{post['confidence']:.2f}",
                post['likes'],
                post['reposts'],
                post['comments'],
                post['keywords']
            ]
            for col, value in enumerate(data, 1):
                cell = ws.cell(row, col, value)
                cell.border = self.border
                if col in [2, 3]:  # Content and translation columns
                    cell.alignment = Alignment(wrap_text=True)

        # All negative posts
        row += 3
        all_negative = self.chinese_analyzer.get_top_posts_by_sentiment_from_db('negative', limit=999999)
        ws[f'A{row}'] = f"💔 부정 포스트 전체 ({len(all_negative)}개)"
        ws[f'A{row}'].font = Font(bold=True, size=12, color="E74C3C")

        row += 1
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.negative_fill
            cell.border = self.border

        for i, post in enumerate(all_negative, 1):
            row += 1
            content = post['content'][:150] + "..." if len(post['content']) > 150 else post['content']
            translation = post.get('translated_content', '') or '[번역 필요]'
            if translation and translation != '[번역 필요]' and len(translation) > 150:
                translation = translation[:150] + "..."

            data = [
                i,
                content,
                translation,
                f"{post['score']:.2f}",
                f"{post['confidence']:.2f}",
                post['likes'],
                post['reposts'],
                post['comments'],
                post['keywords']
            ]
            for col, value in enumerate(data, 1):
                cell = ws.cell(row, col, value)
                cell.border = self.border
                if col in [2, 3]:  # Content and translation columns
                    cell.alignment = Alignment(wrap_text=True)

        # Column widths
        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 50  # Chinese content
        ws.column_dimensions['C'].width = 50  # English translation
        ws.column_dimensions['D'].width = 8
        ws.column_dimensions['E'].width = 8
        ws.column_dimensions['F'].width = 10
        ws.column_dimensions['G'].width = 10
        ws.column_dimensions['H'].width = 10
        ws.column_dimensions['I'].width = 15

    def _create_platform_sheet(self, wb):
        """Platform comparison sheet"""
        ws = wb.create_sheet("📱 플랫폼별 분석")

        ws['A1'] = "플랫폼별 감성 분석"
        ws['A1'].font = Font(bold=True, size=14)

        summary = self.analyzer.get_sentiment_summary()

        row = 3
        headers = ['플랫폼', '카테고리', '총 개수', '긍정', '부정', '중립', 'VADER 평균']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        data_rows = [
            ('Twitter', '게시글', summary['twitter_posts']),
            ('Twitter', '댓글', summary['twitter_replies']),
            ('Reddit', '게시글', summary['reddit_posts']),
            ('Reddit', '댓글', summary['reddit_comments']),
        ]

        for platform, category, stats in data_rows:
            row += 1
            data = [
                platform,
                category,
                stats['total'],
                stats['positive'],
                stats['negative'],
                stats['neutral'],
                f"{stats['avg_vader_score']:.3f}"
            ]
            for col, value in enumerate(data, 1):
                cell = ws.cell(row, col, value)
                cell.border = self.border
                cell.alignment = Alignment(horizontal='center')

        for col in range(1, 8):
            ws.column_dimensions[get_column_letter(col)].width = 15

    def _create_topic_sheet(self, wb):
        """Topic analysis sheet"""
        ws = wb.create_sheet("🎯 주제별 분석")

        ws['A1'] = "주제별 감성 분석"
        ws['A1'].font = Font(bold=True, size=14)

        topic_sentiments = self.extractor.get_sentiment_by_topic()

        row = 3
        headers = ['주제', '총 언급', '긍정', '부정', '중립', '긍정%', '부정%', '중립%']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        sorted_topics = sorted(topic_sentiments.items(), key=lambda x: x[1]['total'], reverse=True)

        for topic, stats in sorted_topics:
            if stats['total'] > 0:
                row += 1
                data = [
                    topic.replace('_', ' ').title(),
                    stats['total'],
                    stats['positive'],
                    stats['negative'],
                    stats['neutral'],
                    f"{stats['positive_pct']:.1f}%",
                    f"{stats['negative_pct']:.1f}%",
                    f"{stats['neutral_pct']:.1f}%"
                ]
                for col, value in enumerate(data, 1):
                    cell = ws.cell(row, col, value)
                    cell.border = self.border
                    cell.alignment = Alignment(horizontal='center')

        for col in range(1, 9):
            ws.column_dimensions[get_column_letter(col)].width = 18

    def _create_keywords_sheet(self, wb):
        """Keywords sheet"""
        ws = wb.create_sheet("🔑 키워드 분석")

        ws['A1'] = "주요 키워드 분석"
        ws['A1'].font = Font(bold=True, size=14)

        twitter_keywords = self.extractor.analyze_twitter_posts()
        reddit_keywords = self.extractor.analyze_reddit_posts()

        # Twitter keywords
        row = 3
        ws[f'A{row}'] = "Twitter 상위 키워드"
        ws[f'A{row}'].font = self.header_font
        ws[f'A{row}'].fill = self.header_fill

        row += 1
        ws.cell(row, 1, "순위").font = self.header_font
        ws.cell(row, 2, "키워드").font = self.header_font
        ws.cell(row, 3, "언급 횟수").font = self.header_font

        for i, (keyword, count) in enumerate(twitter_keywords['top_keywords'][:20], 1):
            row += 1
            ws.cell(row, 1, i).border = self.border
            ws.cell(row, 2, keyword).border = self.border
            ws.cell(row, 3, count).border = self.border

        # Reddit keywords
        row += 2
        ws[f'E{row}'] = "Reddit 상위 키워드"
        ws[f'E{row}'].font = self.header_font
        ws[f'E{row}'].fill = self.header_fill

        row += 1
        ws.cell(row, 5, "순위").font = self.header_font
        ws.cell(row, 6, "키워드").font = self.header_font
        ws.cell(row, 7, "언급 횟수").font = self.header_font

        for i, (keyword, count) in enumerate(reddit_keywords['top_keywords'][:20], 1):
            row += 1
            ws.cell(row, 5, i).border = self.border
            ws.cell(row, 6, keyword).border = self.border
            ws.cell(row, 7, count).border = self.border

        for col in [1, 2, 3, 5, 6, 7]:
            ws.column_dimensions[get_column_letter(col)].width = 15

    def _create_concerns_sheet(self, wb):
        """Concerns analysis sheet"""
        ws = wb.create_sheet("⚠️ 우려사항")

        ws['A1'] = "구체적 우려사항 분석"
        ws['A1'].font = Font(bold=True, size=14)

        concern_summary = self.concern_analyzer.get_summary()
        concerns = concern_summary['concerns']

        ws['A2'] = f"분석 대상: 부정 의견 {concerns['total_negative']}개"

        row = 4
        headers = ['우려 카테고리', '언급 횟수', '비율', '대표 예시']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        sorted_concerns = sorted(
            concerns['concerns'].items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )

        for category, data in sorted_concerns:
            row += 1
            example = data['examples'][0]['text'] if data['examples'] else ''
            row_data = [
                category,
                data['count'],
                f"{data['percentage']:.1f}%",
                example[:200] + "..." if len(example) > 200 else example
            ]
            for col, value in enumerate(row_data, 1):
                cell = ws.cell(row, col, value)
                cell.border = self.border
                if col == 4:
                    cell.alignment = Alignment(wrap_text=True)
                else:
                    cell.alignment = Alignment(horizontal='center')

        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 10
        ws.column_dimensions['D'].width = 60

        # Add all examples
        row += 3
        ws[f'A{row}'] = "모든 예시 (우려사항별)"
        ws[f'A{row}'].font = Font(bold=True, size=12)

        for category, data in sorted_concerns:
            if data['examples']:
                row += 2
                ws[f'A{row}'] = f"【{category}】"
                ws[f'A{row}'].font = Font(bold=True, color="C00000")

                for i, ex in enumerate(data['examples'], 1):
                    row += 1
                    ws[f'A{row}'] = f"{i}."
                    ws[f'B{row}'] = f"[{ex['source']}]"
                    ws[f'C{row}'] = ex['text']
                    ws[f'C{row}'].alignment = Alignment(wrap_text=True)

    def _create_features_sheet(self, wb):
        """Positive features sheet"""
        ws = wb.create_sheet("✨ 긍정 요인")

        ws['A1'] = "긍정 요인 분석"
        ws['A1'].font = Font(bold=True, size=14)

        concern_summary = self.concern_analyzer.get_summary()
        features = concern_summary['positive_features']

        ws['A2'] = f"분석 대상: 긍정 의견 {features['total_positive']}개"

        row = 4
        headers = ['긍정 요인', '언급 횟수', '비율', '대표 예시']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        sorted_features = sorted(
            features['features'].items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )

        for feature, data in sorted_features:
            row += 1
            example = data['examples'][0]['text'] if data['examples'] else ''
            row_data = [
                feature,
                data['count'],
                f"{data['percentage']:.1f}%",
                example[:200] + "..." if len(example) > 200 else example
            ]
            for col, value in enumerate(row_data, 1):
                cell = ws.cell(row, col, value)
                cell.border = self.border
                if col == 4:
                    cell.alignment = Alignment(wrap_text=True)
                else:
                    cell.alignment = Alignment(horizontal='center')

        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 10
        ws.column_dimensions['D'].width = 60

        # Add all examples
        row += 3
        ws[f'A{row}'] = "모든 예시 (긍정 요인별)"
        ws[f'A{row}'].font = Font(bold=True, size=12)

        for feature, data in sorted_features:
            if data['examples']:
                row += 2
                ws[f'A{row}'] = f"【{feature}】"
                ws[f'A{row}'].font = Font(bold=True, color="006100")

                for i, ex in enumerate(data['examples'], 1):
                    row += 1
                    ws[f'A{row}'] = f"{i}."
                    ws[f'B{row}'] = f"[{ex['source']}]"
                    ws[f'C{row}'] = ex['text']
                    ws[f'C{row}'].alignment = Alignment(wrap_text=True)

    def _create_raw_data_sheet(self, wb):
        """Raw sentiment data sheet"""
        ws = wb.create_sheet("📝 전체 감성 데이터")

        ws['A1'] = "전체 감성 분석 데이터 (모든 데이터)"
        ws['A1'].font = Font(bold=True, size=14)

        # Get all sentiment data
        twitter_posts = self.analyzer.analyze_twitter_posts()
        twitter_replies = self.analyzer.analyze_twitter_replies()
        reddit_posts = self.analyzer.analyze_reddit_posts()
        reddit_comments = self.analyzer.analyze_reddit_comments()

        all_data = []
        # Include ALL data, not just samples
        for post in twitter_posts:
            all_data.append({
                'platform': 'Twitter',
                'type': '게시글',
                'content': post.get('content', ''),
                'sentiment': post.get('sentiment', ''),
                'vader_score': post.get('vader_score', 0)
            })

        for reply in twitter_replies:
            all_data.append({
                'platform': 'Twitter',
                'type': '댓글',
                'content': reply.get('content', ''),
                'sentiment': reply.get('sentiment', ''),
                'vader_score': reply.get('vader_score', 0)
            })

        for post in reddit_posts:
            all_data.append({
                'platform': 'Reddit',
                'type': '게시글',
                'content': post.get('title', '') + ' ' + post.get('content', ''),
                'sentiment': post.get('sentiment', ''),
                'vader_score': post.get('vader_score', 0)
            })

        for comment in reddit_comments:
            all_data.append({
                'platform': 'Reddit',
                'type': '댓글',
                'content': comment.get('content', ''),
                'sentiment': comment.get('sentiment', ''),
                'vader_score': comment.get('vader_score', 0)
            })

        # Headers
        row = 3
        headers = ['#', '플랫폼', '유형', '감성', 'VADER 점수', '내용']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        # Data
        for i, item in enumerate(all_data, 1):
            row += 1
            ws.cell(row, 1, i).border = self.border
            ws.cell(row, 2, item['platform']).border = self.border
            ws.cell(row, 3, item['type']).border = self.border

            sentiment_cell = ws.cell(row, 4, item['sentiment'])
            sentiment_cell.border = self.border
            if item['sentiment'] == 'positive':
                sentiment_cell.fill = self.positive_fill
            elif item['sentiment'] == 'negative':
                sentiment_cell.fill = self.negative_fill
            else:
                sentiment_cell.fill = self.neutral_fill

            ws.cell(row, 5, f"{item['vader_score']:.3f}").border = self.border
            content_cell = ws.cell(row, 6, item['content'])
            content_cell.border = self.border
            content_cell.alignment = Alignment(wrap_text=True)

        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 10
        ws.column_dimensions['C'].width = 10
        ws.column_dimensions['D'].width = 10
        ws.column_dimensions['E'].width = 12
        ws.column_dimensions['F'].width = 80

    def _create_sentiment_distribution_sheet(self, wb):
        """Detailed sentiment distribution"""
        ws = wb.create_sheet("📈 감성 분포 상세")

        ws['A1'] = "감성 점수 분포 분석"
        ws['A1'].font = Font(bold=True, size=14)

        # Get all sentiment data with scores
        twitter_posts = self.analyzer.analyze_twitter_posts()
        twitter_replies = self.analyzer.analyze_twitter_replies()
        reddit_posts = self.analyzer.analyze_reddit_posts()
        reddit_comments = self.analyzer.analyze_reddit_comments()

        # Collect all scores
        all_scores = {
            'Twitter 게시글': [p.get('vader_score', 0) for p in twitter_posts],
            'Twitter 댓글': [r.get('vader_score', 0) for r in twitter_replies],
            'Reddit 게시글': [p.get('vader_score', 0) for p in reddit_posts],
            'Reddit 댓글': [c.get('vader_score', 0) for c in reddit_comments]
        }

        row = 3
        ws[f'A{row}'] = "VADER 점수 범위별 분포"
        ws[f'A{row}'].font = Font(bold=True, size=12)

        # Score ranges
        ranges = [
            ('매우 부정 (-1.0 ~ -0.6)', -1.0, -0.6),
            ('부정 (-0.6 ~ -0.2)', -0.6, -0.2),
            ('약간 부정 (-0.2 ~ -0.05)', -0.2, -0.05),
            ('중립 (-0.05 ~ 0.05)', -0.05, 0.05),
            ('약간 긍정 (0.05 ~ 0.2)', 0.05, 0.2),
            ('긍정 (0.2 ~ 0.6)', 0.2, 0.6),
            ('매우 긍정 (0.6 ~ 1.0)', 0.6, 1.0)
        ]

        row += 1
        headers = ['점수 범위', 'Twitter 게시글', 'Twitter 댓글', 'Reddit 게시글', 'Reddit 댓글', '전체']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        for range_name, min_score, max_score in ranges:
            row += 1
            ws.cell(row, 1, range_name).border = self.border

            total_count = 0
            for col_idx, (category, scores) in enumerate(all_scores.items(), 2):
                count = sum(1 for s in scores if min_score <= s < max_score)
                total_count += count
                cell = ws.cell(row, col_idx, count)
                cell.border = self.border
                cell.alignment = Alignment(horizontal='center')

            ws.cell(row, 6, total_count).border = self.border
            ws.cell(row, 6).alignment = Alignment(horizontal='center')
            ws.cell(row, 6).font = Font(bold=True)

        # Statistics
        row += 3
        ws[f'A{row}'] = "통계 요약"
        ws[f'A{row}'].font = Font(bold=True, size=12)

        row += 1
        headers = ['구분', '평균', '최대', '최소', '표준편차']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border

        for category, scores in all_scores.items():
            if scores:
                row += 1
                import statistics
                ws.cell(row, 1, category).border = self.border
                ws.cell(row, 2, f"{statistics.mean(scores):.3f}").border = self.border
                ws.cell(row, 3, f"{max(scores):.3f}").border = self.border
                ws.cell(row, 4, f"{min(scores):.3f}").border = self.border
                ws.cell(row, 5, f"{statistics.stdev(scores):.3f}" if len(scores) > 1 else "N/A").border = self.border

        for col in range(1, 7):
            ws.column_dimensions[get_column_letter(col)].width = 20

    def _create_filtering_sheet(self, wb):
        """Data filtering statistics sheet"""
        ws = wb.create_sheet("📊 필터링 통계")

        ws['A1'] = "데이터 필터링 통계"
        ws['A1'].font = Font(bold=True, size=14)

        stats = self.processor.get_stats()

        row = 3
        headers = ['구분', '원본 데이터', '필터링 후', '포함률']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')

        data_rows = [
            ('Twitter 게시글', stats['twitter_posts']),
            ('Twitter 댓글', stats['twitter_replies']),
            ('Reddit 게시글', stats['reddit_posts']),
            ('Reddit 댓글', stats['reddit_comments']),
        ]

        for name, stat in data_rows:
            row += 1
            row_data = [
                name,
                stat['total'],
                stat['filtered'],
                f"{stat['percentage']:.1f}%"
            ]
            for col, value in enumerate(row_data, 1):
                cell = ws.cell(row, col, value)
                cell.border = self.border
                cell.alignment = Alignment(horizontal='center')

        for col in range(1, 5):
            ws.column_dimensions[get_column_letter(col)].width = 18

    def _create_transition_comparison_sheet(self, wb):
        """사람 배달 vs 로봇/드론 배달 비교"""
        ws = wb.create_sheet("🔄 전환 분석 비교")

        ws['A1'] = "사람 배달 → 로봇/드론 배달 전환 분석"
        ws['A1'].font = Font(bold=True, size=16)
        ws['A2'] = "각 측면별 문제점과 해결책 비교"

        comparison = self.transition_analyzer.get_comparison_summary()

        row = 4
        headers = ['측면', '사람 배달 문제', '언급 수', '로봇/드론 해결책', '언급 수']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center', wrap_text=True)

        for comp in comparison['comparisons']:
            row += 1
            # Aspect
            ws.cell(row, 1, comp['aspect']).border = self.border
            ws.cell(row, 1).alignment = Alignment(horizontal='center', vertical='top')
            ws.cell(row, 1).font = Font(bold=True, size=11)

            # Human problem
            problem_cell = ws.cell(row, 2, comp['human_problem']['title'])
            problem_cell.border = self.border
            problem_cell.fill = self.problem_fill
            problem_cell.alignment = Alignment(wrap_text=True, vertical='top')

            ws.cell(row, 3, comp['human_problem']['data'].get('count', 0)).border = self.border
            ws.cell(row, 3).alignment = Alignment(horizontal='center', vertical='top')

            # Robot solution
            solution_cell = ws.cell(row, 4, comp['robot_solution']['title'])
            solution_cell.border = self.border
            solution_cell.fill = self.solution_fill
            solution_cell.alignment = Alignment(wrap_text=True, vertical='top')

            ws.cell(row, 5, comp['robot_solution']['data'].get('count', 0)).border = self.border
            ws.cell(row, 5).alignment = Alignment(horizontal='center', vertical='top')

        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 30
        ws.column_dimensions['C'].width = 12
        ws.column_dimensions['D'].width = 30
        ws.column_dimensions['E'].width = 12

    def _create_human_delivery_issues_sheet(self, wb):
        """사람 배달 문제점 상세"""
        ws = wb.create_sheet("❌ 사람 배달 문제")

        ws['A1'] = "사람 배달의 문제점 상세 분석"
        ws['A1'].font = Font(bold=True, size=14)

        insights = self.transition_analyzer.get_transition_insights()
        human_issues = insights['human_delivery_issues']['categories']

        # Summary
        row = 3
        ws[f'A{row}'] = f"총 {insights['human_delivery_issues']['total_mentions']}개 언급"
        ws[f'A{row}'].font = Font(bold=True, size=12, color="C00000")

        # Categories
        row += 2
        for category, data in human_issues.items():
            if data['count'] > 0:
                ws[f'A{row}'] = f"【{category.replace('_', ' ').title()}】"
                ws[f'A{row}'].font = Font(bold=True, size=12, color="C00000")
                ws[f'B{row}'] = f"{data['count']}개 ({data['percentage']:.1f}%)"
                ws[f'B{row}'].font = Font(bold=True)

                row += 1
                ws.cell(row, 1, "#").font = self.header_font
                ws.cell(row, 2, "출처").font = self.header_font
                ws.cell(row, 3, "날짜").font = self.header_font
                ws.cell(row, 4, "내용").font = self.header_font

                for i, ex in enumerate(data['examples'], 1):
                    row += 1
                    ws.cell(row, 1, i).border = self.border
                    ws.cell(row, 2, ex['source']).border = self.border
                    ws.cell(row, 3, ex.get('date', '')[:10]).border = self.border
                    content_cell = ws.cell(row, 4, ex['text'])
                    content_cell.border = self.border
                    content_cell.alignment = Alignment(wrap_text=True)

                row += 2

        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 12
        ws.column_dimensions['D'].width = 100

    def _create_robot_delivery_advantages_sheet(self, wb):
        """로봇/드론 배달 장점 상세"""
        ws = wb.create_sheet("✅ 로봇 배달 장점")

        ws['A1'] = "로봇/드론 배달의 장점 상세 분석"
        ws['A1'].font = Font(bold=True, size=14)

        insights = self.transition_analyzer.get_transition_insights()
        robot_advantages = insights['robot_advantages']['categories']

        # Summary
        row = 3
        ws[f'A{row}'] = f"총 {insights['robot_advantages']['total_mentions']}개 언급"
        ws[f'A{row}'].font = Font(bold=True, size=12, color="006100")

        # Categories
        row += 2
        for category, data in robot_advantages.items():
            if data['count'] > 0:
                ws[f'A{row}'] = f"【{category.replace('_', ' ').title()}】"
                ws[f'A{row}'].font = Font(bold=True, size=12, color="006100")
                ws[f'B{row}'] = f"{data['count']}개 ({data['percentage']:.1f}%)"
                ws[f'B{row}'].font = Font(bold=True)

                row += 1
                ws.cell(row, 1, "#").font = self.header_font
                ws.cell(row, 2, "출처").font = self.header_font
                ws.cell(row, 3, "날짜").font = self.header_font
                ws.cell(row, 4, "내용").font = self.header_font

                for i, ex in enumerate(data['examples'], 1):
                    row += 1
                    ws.cell(row, 1, i).border = self.border
                    ws.cell(row, 2, ex['source']).border = self.border
                    ws.cell(row, 3, ex.get('date', '')[:10]).border = self.border
                    content_cell = ws.cell(row, 4, ex['text'])
                    content_cell.border = self.border
                    content_cell.alignment = Alignment(wrap_text=True)

                row += 2

        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 12
        ws.column_dimensions['D'].width = 100

    def _create_transition_drivers_sheet(self, wb):
        """전환 동인 상세"""
        ws = wb.create_sheet("🚀 전환 동인")

        ws['A1'] = "사람→로봇 배달 전환 동인 분석"
        ws['A1'].font = Font(bold=True, size=14)

        insights = self.transition_analyzer.get_transition_insights()
        transition_drivers = insights['transition_drivers']['categories']

        # Summary
        row = 3
        ws[f'A{row}'] = f"총 {insights['transition_drivers']['total_mentions']}개 언급"
        ws[f'A{row}'].font = Font(bold=True, size=12, color="667eea")

        # Categories
        row += 2
        for category, data in transition_drivers.items():
            if data['count'] > 0:
                ws[f'A{row}'] = f"【{category.replace('_', ' ').title()}】"
                ws[f'A{row}'].font = Font(bold=True, size=12, color="4472C4")
                ws[f'B{row}'] = f"{data['count']}개 ({data['percentage']:.1f}%)"
                ws[f'B{row}'].font = Font(bold=True)

                row += 1
                ws.cell(row, 1, "#").font = self.header_font
                ws.cell(row, 2, "출처").font = self.header_font
                ws.cell(row, 3, "날짜").font = self.header_font
                ws.cell(row, 4, "내용").font = self.header_font

                for i, ex in enumerate(data['examples'], 1):
                    row += 1
                    ws.cell(row, 1, i).border = self.border
                    ws.cell(row, 2, ex['source']).border = self.border
                    ws.cell(row, 3, ex.get('date', '')[:10]).border = self.border
                    content_cell = ws.cell(row, 4, ex['text'])
                    content_cell.border = self.border
                    content_cell.alignment = Alignment(wrap_text=True)

                row += 2

        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 12
        ws.column_dimensions['D'].width = 100


if __name__ == '__main__':
    exporter = ExcelExporter()
    filename = exporter.export_all()
    print(f"\n✅ Export complete: {filename}")
