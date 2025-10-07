# Data Category System Guide

## Overview

**중요**: 크롤링 단계에서는 **모든 데이터를 필터링 없이 저장**합니다.
분석 단계에서 전처리(필터링) 후 의미있는 데이터에만 `data_category`를 설정합니다.

## Data Categories

1. **robot_delivery** (기본값)
   - 로봇/드론 배달 관련 데이터
   - 기존에 수집된 모든 데이터는 이 카테고리

2. **human_delivery_issues**
   - 사람이 하는 배달의 문제점 관련 데이터
   - 배달 기사 처우, 임금, 안전 문제 등

3. **general**
   - 일반 배달 또는 미분류 데이터

## 데이터 흐름

```
Step 1: 크롤링 (Raw Data Collection)
  키워드 검색 → 모든 데이터 수집 → DB 저장 (data_category = NULL)

Step 2: 분석/전처리 (Post-Processing)
  Raw 데이터 → ContentFilter로 필터링 → 의미있는 데이터만 data_category 설정
```

## 사용 예시

### Step 1: Raw 데이터 수집

#### 로봇 배달 키워드로 수집
```bash
python main.py --source twitter
python main.py --source reddit
# → 모든 데이터가 data_category=NULL로 저장됨
```

#### 사람 배달 문제 키워드로 수집
```bash
python crawl_human_delivery.py
# → 모든 데이터가 data_category=NULL로 저장됨
```

### Step 2: 데이터 카테고리 설정 (전처리)

```bash
# Raw 데이터를 분석하여 의미있는 데이터만 카테고리 설정
python update_data_category.py

# 출력 예시:
# 🔍 Searching for data matching keywords for category: human_delivery_issues
#   Keywords: delivery driver problems, gig worker...
#
# 📊 Processing twitter_posts...
#   ✅ DoorDash driver issues with... → human_delivery_issues
#   ✅ Uber Eats pay problems... → human_delivery_issues
#   → Categorized 45 items in twitter_posts
#
# ✅ Total categorized: 120 items as 'human_delivery_issues'
```

### 전체 워크플로우

```bash
# 1. 로봇 배달 데이터 수집
python main.py --source all

# 2. 사람 배달 문제 데이터 수집
python crawl_human_delivery.py

# 3. 카테고리 설정 (필터링 & 분류)
python update_data_category.py

# 4. 결과 확인
python view_category_stats.py
```

## 데이터 조회

### 카테고리별 통계 확인

```bash
python view_category_stats.py
```

### Python에서 카테고리별 조회

```python
from database import Database

db = Database()

# 특정 카테고리 데이터 조회
robot_data = db.get_data_by_category('robot_delivery')
human_data = db.get_data_by_category('human_delivery_issues')

# 카테고리별 통계
stats = db.get_category_stats()
print(stats)
# {
#   'twitter': {'robot_delivery': 169, 'human_delivery_issues': 0},
#   'reddit': {'robot_delivery': 927, 'human_delivery_issues': 0},
#   ...
# }
```

## 데이터베이스 스키마

모든 테이블에 `data_category` 컬럼 추가됨:

```sql
-- twitter_posts
CREATE TABLE twitter_posts (
    ...
    data_category TEXT DEFAULT 'robot_delivery'
);

-- reddit_posts, twitter_replies, reddit_comments, articles 모두 동일
```

## 주요 파일

- `migrate_add_data_category.py` - 데이터베이스 마이그레이션 스크립트
- `crawl_human_delivery.py` - 사람 배달 문제 수집 스크립트
- `view_category_stats.py` - 카테고리별 통계 조회
- `config.py` - `HUMAN_DELIVERY_KEYWORDS` 설정

## 검색 키워드

### 로봇 배달 키워드 (SEARCH_KEYWORDS)
- autonomous delivery robot
- robot delivery service
- Starship robot
- Nuro delivery
- 등...

### 사람 배달 문제 키워드 (HUMAN_DELIVERY_KEYWORDS)
- delivery driver problems
- gig worker delivery
- doordash driver issues
- uber eats driver
- delivery driver shortage
- delivery driver safety
- delivery driver pay
- delivery worker exploitation
- 등...

## 중요 사항

✅ **크롤링**: 모든 데이터를 필터링 없이 저장 (data_category=NULL)
✅ **전처리**: `update_data_category.py`로 ContentFilter 적용 + 카테고리 설정
✅ **키워드 매칭**: 키워드가 포함된 데이터만 필터링 대상
✅ **관련성 검증**: ContentFilter로 실제 의미있는 데이터인지 확인
✅ **선택적 카테고리**: 의미있는 데이터만 카테고리 설정, 나머지는 NULL 유지

## 주요 파일

- `crawlers/twitter_crawler.py` - Twitter 크롤러 (필터링 제거, 모든 데이터 저장)
- `crawlers/reddit_crawler.py` - Reddit 크롤러 (필터링 제거, 모든 데이터 저장)
- `update_data_category.py` - **핵심**: Raw 데이터 분석 & 카테고리 설정
- `crawl_human_delivery.py` - 사람 배달 문제 키워드로 수집
- `view_category_stats.py` - 카테고리별 통계 조회
- `migrate_add_data_category.py` - DB 마이그레이션 스크립트
