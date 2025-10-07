# ADR Crawler

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

자율배달로봇(Autonomous Delivery Robot) 관련 소셜미디어 데이터를 수집하고 분석하는 시스템입니다.

> 이 프로젝트는 연구 및 학습 목적으로 제작되었습니다. 각 플랫폼의 이용 약관과 robots.txt를 준수하여 사용하세요.

## 주요 기능

### 데이터 수집
- **X(Twitter)**: ADR 관련 트윗 및 답글 수집
- **Reddit**: ADR 관련 게시글 및 댓글 수집
- **BBC News**: ADR 관련 뉴스 기사 수집
- **Weibo(微博)**: 중국 소셜미디어 데이터 수집

### 데이터 분석
- **감정 분석**: 영어(VADER), 중문(SnowNLP) 감정 분석
- **키워드 추출**: 주요 키워드 및 관심사 추출
- **트렌드 분석**: 시간별 감정 변화 및 트렌드 분석
- **데이터 내보내기**: Excel, JSON 포맷 지원

### 웹 인터페이스
- Flask 기반 REST API
- 실시간 크롤링 상태 확인
- 데이터 통계 및 시각화

## 프로젝트 구조

```
adr-crawler/
├── main.py                       # CLI 진입점
├── app.py                        # Flask 웹 API
├── config.py                     # 전역 설정
├── database.py                   # 데이터베이스 레이어
├── data_processor.py             # 데이터 전처리
├── content_filter.py             # 컨텐츠 필터링
│
├── crawlers/                     # 크롤러 모듈
│   ├── twitter_crawler.py        # Twitter/X 크롤러 (Selenium)
│   ├── reddit_crawler.py         # Reddit 크롤러 (API)
│   ├── bbc_crawler.py            # BBC News 크롤러 (BeautifulSoup)
│   └── weibo_crawler.py          # Weibo 크롤러 (weibo-search)
│
├── analyzers/                    # 분석 모듈
│   ├── sentiment_analyzer.py         # 영어 감정 분석 (VADER)
│   ├── sentiment_analyzer_chinese.py # 중문 감정 분석 (SnowNLP)
│   ├── keyword_extractor.py          # 키워드 추출
│   ├── concern_feature_analyzer.py   # 관심사 분석
│   └── transition_analyzer.py        # 트렌드 변화 분석
│
├── scripts/                      # 유틸리티 스크립트
│   ├── export/                   # 데이터 내보내기
│   │   ├── export_to_excel.py
│   │   ├── export_sentiment_to_excel.py
│   │   ├── json_to_excel.py
│   │   └── generate_report.py
│   ├── weibo/                    # Weibo 관련 스크립트
│   │   ├── analyze_weibo.py
│   │   ├── save_weibo_sentiment_to_db.py
│   │   └── filter_and_reanalyze_weibo.py
│   └── utils/                    # 기타 유틸리티
│       ├── view_data.py
│       ├── view_category_stats.py
│       └── preprocess_data.py
│
├── data/                         # 데이터 저장소
│   ├── adr_data.db              # SQLite 데이터베이스
│   └── *.xlsx                   # 분석 결과 파일
│
├── static/                       # 웹 정적 파일
├── templates/                    # Flask 템플릿
└── requirements.txt             # Python 패키지
```

## 설치 방법

### 1. Python 가상환경 생성
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

### 2. 필요한 패키지 설치
```bash
pip install -r requirements.txt
```

### 3. 환경변수 설정
`.env` 파일을 생성하고 다음 내용을 입력:

```bash
# Twitter/X 계정 정보 (Selenium 로그인용)
TWITTER_USERNAME=your_username
TWITTER_PASSWORD=your_password
TWITTER_PHONE=your_phone_number

# Reddit API 키
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USER_AGENT=ADR-Crawler/1.0

# OpenAI API (선택사항 - 고급 분석용)
OPENAI_API_KEY=your_api_key
```

## API 키 발급

### Twitter/X API
1. [Twitter Developer Portal](https://developer.twitter.com/en/portal/dashboard) 접속
2. 프로젝트 생성 및 앱 등록
3. API Key, API Secret, Bearer Token 발급
4. `.env` 파일에 입력

### Reddit API
1. [Reddit Apps](https://www.reddit.com/prefs/apps) 접속
2. "create another app..." 클릭
3. script 타입으로 앱 생성
4. Client ID, Client Secret 확인
5. `.env` 파일에 입력

**참고**: BBC는 별도 API 키가 필요없습니다 (웹 스크래핑 방식)

## 사용 방법

### 1. CLI를 통한 크롤링

#### 모든 소스에서 크롤링
```bash
python main.py
```

#### 특정 소스만 크롤링
```bash
python main.py --source twitter   # Twitter/X만
python main.py --source reddit    # Reddit만
python main.py --source bbc       # BBC News만
python main.py --source all       # 모든 소스
```

#### 데이터베이스 통계 확인
```bash
python main.py --stats
```

### 2. 웹 인터페이스

#### Flask 앱 실행
```bash
python app.py
```

브라우저에서 `http://localhost:5000` 접속

#### 주요 API 엔드포인트
- `GET /api/stats` - 데이터베이스 통계
- `POST /api/crawl` - 크롤링 시작
- `GET /api/data/<source>` - 소스별 데이터 조회
- `GET /api/twitter/replies/<tweet_id>` - 트윗 답글 조회
- `GET /api/reddit/comments/<post_id>` - Reddit 댓글 조회

### 3. 데이터 분석

#### 감정 분석 실행
```bash
# 영어 데이터 감정 분석
python analyzers/sentiment_analyzer.py

# 중문 데이터 감정 분석
python analyzers/sentiment_analyzer_chinese.py
```

#### 데이터 내보내기
```bash
# Excel 형식으로 내보내기
python scripts/export/export_to_excel.py

# 감정 분석 결과 포함 내보내기
python scripts/export/export_sentiment_to_excel.py

# 분석 보고서 생성
python scripts/export/generate_report.py
```

#### 데이터 조회
```bash
# 데이터베이스 내용 확인
python scripts/utils/view_data.py

# 카테고리별 통계
python scripts/utils/view_category_stats.py
```

## 데이터베이스 스키마

### 주요 테이블

#### articles (BBC 뉴스 기사)
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INTEGER | 고유 ID (PK) |
| source | TEXT | 출처 (BBC) |
| title | TEXT | 기사 제목 |
| content | TEXT | 본문 내용 |
| url | TEXT | 기사 URL (UNIQUE) |
| author | TEXT | 작성자 |
| published_date | TEXT | 발행일 (ISO 8601) |
| crawled_date | TEXT | 크롤링일 (ISO 8601) |
| keywords | TEXT | 검색 키워드 |
| data_category | TEXT | 데이터 카테고리 |
| language | TEXT | 언어 코드 |
| sentiment_score | REAL | 감정 점수 (-1~1) |
| sentiment_label | TEXT | 감정 레이블 |

#### twitter_posts (트위터 게시글)
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INTEGER | 고유 ID (PK) |
| tweet_id | TEXT | 트윗 ID (UNIQUE) |
| username | TEXT | 사용자명 |
| user_id | TEXT | 사용자 ID |
| content | TEXT | 트윗 내용 |
| url | TEXT | 트윗 URL |
| likes | INTEGER | 좋아요 수 |
| retweets | INTEGER | 리트윗 수 |
| replies | INTEGER | 답글 수 |
| posted_date | TEXT | 게시일 (ISO 8601) |
| crawled_date | TEXT | 크롤링일 (ISO 8601) |
| keywords | TEXT | 검색 키워드 |
| data_category | TEXT | 데이터 카테고리 |
| language | TEXT | 언어 코드 |
| sentiment_score | REAL | 감정 점수 |
| sentiment_label | TEXT | 감정 레이블 |

#### twitter_replies (트위터 답글)
트위터 게시글에 대한 답글 데이터 (외래키: tweet_id → twitter_posts.tweet_id)

#### reddit_posts (레딧 게시글)
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INTEGER | 고유 ID (PK) |
| post_id | TEXT | 게시글 ID (UNIQUE) |
| subreddit | TEXT | 서브레딧명 |
| title | TEXT | 제목 |
| content | TEXT | 본문 내용 |
| url | TEXT | 게시글 URL |
| author | TEXT | 작성자 |
| score | INTEGER | 점수 (업보트-다운보트) |
| num_comments | INTEGER | 댓글 수 |
| posted_date | TEXT | 게시일 (ISO 8601) |
| crawled_date | TEXT | 크롤링일 (ISO 8601) |
| keywords | TEXT | 검색 키워드 |
| data_category | TEXT | 데이터 카테고리 |
| language | TEXT | 언어 코드 |
| sentiment_score | REAL | 감정 점수 |
| sentiment_label | TEXT | 감정 레이블 |

#### reddit_comments (레딧 댓글)
레딧 게시글에 대한 댓글 데이터 (외래키: post_id → reddit_posts.post_id)

#### weibo_posts (웨이보 게시글)
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INTEGER | 고유 ID (PK) |
| weibo_id | TEXT | 웨이보 ID (UNIQUE) |
| username | TEXT | 사용자명 |
| content | TEXT | 게시글 내용 |
| url | TEXT | 웨이보 URL |
| likes | INTEGER | 좋아요 수 |
| reposts | INTEGER | 리포스트 수 |
| comments | INTEGER | 댓글 수 |
| posted_date | TEXT | 게시일 (ISO 8601) |
| crawled_date | TEXT | 크롤링일 (ISO 8601) |
| keywords | TEXT | 검색 키워드 |
| language | TEXT | 언어 코드 (zh) |
| sentiment_score | REAL | 감정 점수 |
| sentiment_label | TEXT | 감정 레이블 |

## 검색 키워드

### 영어 키워드 (Twitter, Reddit, BBC)
`config.py`의 `SEARCH_KEYWORDS`:
- autonomous delivery robot
- robot delivery service
- delivery robot
- drone delivery
- delivery drone
- Starship robot
- Nuro delivery
- sidewalk robot

### 중문 키워드 (Weibo)
`config.py`의 `WEIBO_KEYWORDS`:
- 配送机器人 (delivery robot)
- 无人配送 (unmanned delivery)
- 自动配送 (automatic delivery)
- 末端配送机器人 (last-mile delivery robot)
- 美团机器人 (Meituan robot)
- 京东机器人 (JD robot)

## 데이터 처리 워크플로우

```
1. 데이터 수집
   └─> Twitter/Reddit/BBC/Weibo 크롤링
       └─> 원본 데이터 DB 저장 (data_category=NULL)

2. 데이터 전처리
   └─> ContentFilter로 관련성 필터링
       └─> 언어 감지 (language 컬럼 업데이트)

3. 감정 분석
   └─> 영어: VADER 감정 분석
   └─> 중문: SnowNLP 감정 분석
       └─> sentiment_score, sentiment_label 업데이트

4. 데이터 내보내기
   └─> Excel/JSON 형식으로 내보내기
       └─> 분석 보고서 생성
```

## 주의사항

### 1. API 사용 제한
- **Twitter**: Selenium 사용 (로그인 필요), 봇 감지 주의
- **Reddit**: 분당 60 요청 제한
- **BBC**: robots.txt 준수, Rate Limiting 적용
- **Weibo**: weibo-search 패키지 사용

### 2. 크롤링 설정
- `config.py`의 `CRAWL_DELAY`로 요청 간격 조절 (기본 2초)
- `MAX_RETRIES`: 실패 시 재시도 횟수 (기본 3회)
- `TIMEOUT`: 요청 타임아웃 (기본 30초)

### 3. 데이터베이스
- SQLite WAL 모드 사용 (동시 읽기/쓰기 지원)
- 데이터베이스 경로: `data/adr_data.db`
- 자동 중복 제거 (URL/ID 기반 UNIQUE 제약)

### 4. 데이터 보안
- `.env` 파일을 `.gitignore`에 추가 (API 키 보호)
- 민감한 정보는 환경변수로 관리

## 트러블슈팅

### Twitter 로그인 실패
```bash
# Chrome 드라이버 업데이트
pip install --upgrade undetected-chromedriver

# 수동 로그인 후 쿠키 저장 기능 사용
```

### Reddit API 인증 오류
```bash
# Reddit App 설정 확인
# https://www.reddit.com/prefs/apps

# User Agent 형식: <platform>:<app ID>:<version> (by /u/<reddit username>)
REDDIT_USER_AGENT="python:adr-crawler:v1.0 (by /u/yourusername)"
```

### 데이터베이스 잠김 오류
```bash
# WAL 모드 확인
sqlite3 data/adr_data.db "PRAGMA journal_mode;"

# WAL 모드로 변경
sqlite3 data/adr_data.db "PRAGMA journal_mode=WAL;"
```

## 개발 가이드

### 새로운 크롤러 추가
1. `crawlers/` 디렉토리에 새 파일 생성
2. 기본 크롤러 인터페이스 구현
3. `database.py`에 테이블 추가
4. `main.py`에 크롤러 등록

### 새로운 분석기 추가
1. `analyzers/` 디렉토리에 새 파일 생성
2. 분석 로직 구현
3. `export/` 스크립트에 통합

## 참고 문서

- [API.md](./API.md) - Flask REST API 문서
- [CLAUDE.md](./CLAUDE.md) - Claude Code용 프로젝트 가이드
- [DATA_CATEGORY_GUIDE.md](./DATA_CATEGORY_GUIDE.md) - 데이터 카테고리 시스템

## 라이선스

이 프로젝트는 [MIT License](./LICENSE) 하에 배포됩니다.

## 주의사항

이 도구는 연구 및 교육 목적으로만 사용해야 합니다. 다음 사항을 준수하세요:

- ✅ 각 플랫폼의 이용약관 및 API 정책 준수
- ✅ robots.txt 준수
- ✅ Rate limiting 및 크롤링 간격 설정
- ✅ 개인정보 보호 관련 법규 준수
- ✅ 상업적 사용 전 해당 플랫폼의 승인 필요
