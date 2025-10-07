# API Documentation

ADR Crawler Flask REST API 문서입니다.

## Base URL

```
http://localhost:5000
```

## 인증

현재 API는 인증이 필요없습니다. 로컬 개발 환경에서만 사용됩니다.

## Endpoints

### 1. 데이터베이스 통계 조회

**GET** `/api/stats`

데이터베이스에 저장된 데이터의 통계를 반환합니다.

#### Response

```json
{
  "twitter_posts": 150,
  "twitter_replies": 320,
  "reddit_posts": 89,
  "reddit_comments": 234,
  "articles": 45,
  "weibo_posts": 76
}
```

#### Example

```bash
curl http://localhost:5000/api/stats
```

---

### 2. 크롤링 시작

**POST** `/api/crawl`

지정된 소스에서 크롤링을 시작합니다. 크롤링은 백그라운드 스레드에서 실행됩니다.

#### Request Body

```json
{
  "source": "twitter"
}
```

**Parameters:**
- `source` (string, required): 크롤링할 소스 (`twitter`, `reddit`, `bbc`, `all`)

#### Response

```json
{
  "status": "started",
  "source": "twitter",
  "message": "Crawling started in background"
}
```

#### Example

```bash
curl -X POST http://localhost:5000/api/crawl \
  -H "Content-Type: application/json" \
  -d '{"source": "twitter"}'
```

---

### 3. 소스별 데이터 조회

**GET** `/api/data/<source>`

특정 소스의 데이터를 조회합니다.

#### Parameters

- `source` (string, path): 데이터 소스 (`twitter`, `reddit`, `bbc`, `weibo`)
- `limit` (integer, query, optional): 반환할 데이터 개수 (기본값: 100)
- `offset` (integer, query, optional): 오프셋 (기본값: 0)

#### Response

```json
{
  "source": "twitter",
  "count": 10,
  "data": [
    {
      "id": 1,
      "tweet_id": "1234567890",
      "username": "user123",
      "content": "Autonomous delivery robots are amazing!",
      "likes": 42,
      "retweets": 10,
      "replies": 5,
      "posted_date": "2024-10-01T12:00:00",
      "crawled_date": "2024-10-07T10:00:00",
      "sentiment_score": 0.8,
      "sentiment_label": "positive"
    }
  ]
}
```

#### Example

```bash
# 기본 조회
curl http://localhost:5000/api/data/twitter

# 페이지네이션
curl http://localhost:5000/api/data/twitter?limit=20&offset=40
```

---

### 4. 트위터 답글 조회

**GET** `/api/twitter/replies/<tweet_id>`

특정 트윗에 대한 답글을 조회합니다.

#### Parameters

- `tweet_id` (string, path): 트윗 ID

#### Response

```json
{
  "tweet_id": "1234567890",
  "count": 5,
  "replies": [
    {
      "id": 1,
      "reply_id": "9876543210",
      "username": "replier123",
      "content": "I agree!",
      "likes": 5,
      "posted_date": "2024-10-01T12:30:00"
    }
  ]
}
```

#### Example

```bash
curl http://localhost:5000/api/twitter/replies/1234567890
```

---

### 5. Reddit 댓글 조회

**GET** `/api/reddit/comments/<post_id>`

특정 Reddit 게시글에 대한 댓글을 조회합니다.

#### Parameters

- `post_id` (string, path): Reddit 게시글 ID

#### Response

```json
{
  "post_id": "abc123",
  "count": 8,
  "comments": [
    {
      "id": 1,
      "comment_id": "xyz789",
      "author": "redditor123",
      "content": "Great post!",
      "score": 15,
      "posted_date": "2024-10-01T14:00:00"
    }
  ]
}
```

#### Example

```bash
curl http://localhost:5000/api/reddit/comments/abc123
```

---

### 6. 감정 분석 결과 조회

**GET** `/api/sentiment/<source>`

특정 소스의 감정 분석 결과를 조회합니다.

#### Parameters

- `source` (string, path): 데이터 소스 (`twitter`, `reddit`, `bbc`, `weibo`)
- `start_date` (string, query, optional): 시작일 (ISO 8601 format: `YYYY-MM-DD`)
- `end_date` (string, query, optional): 종료일 (ISO 8601 format: `YYYY-MM-DD`)

#### Response

```json
{
  "source": "twitter",
  "period": {
    "start": "2024-09-01",
    "end": "2024-10-07"
  },
  "statistics": {
    "total": 150,
    "positive": 80,
    "neutral": 50,
    "negative": 20,
    "average_score": 0.35
  },
  "data": [
    {
      "id": 1,
      "content": "Delivery robots are great!",
      "sentiment_score": 0.8,
      "sentiment_label": "positive",
      "posted_date": "2024-10-01T12:00:00"
    }
  ]
}
```

#### Example

```bash
# 전체 기간
curl http://localhost:5000/api/sentiment/twitter

# 특정 기간
curl "http://localhost:5000/api/sentiment/twitter?start_date=2024-09-01&end_date=2024-10-01"
```

---

## 에러 응답

모든 API 엔드포인트는 에러 발생 시 다음 형식으로 응답합니다:

```json
{
  "error": "Error message description"
}
```

### HTTP 상태 코드

- `200 OK`: 요청 성공
- `400 Bad Request`: 잘못된 요청 (필수 파라미터 누락 등)
- `404 Not Found`: 리소스를 찾을 수 없음
- `500 Internal Server Error`: 서버 내부 오류

---

## Python 클라이언트 예제

```python
import requests

BASE_URL = "http://localhost:5000"

# 1. 통계 조회
response = requests.get(f"{BASE_URL}/api/stats")
stats = response.json()
print(f"Twitter posts: {stats['twitter_posts']}")

# 2. 크롤링 시작
response = requests.post(
    f"{BASE_URL}/api/crawl",
    json={"source": "twitter"}
)
print(response.json())

# 3. 데이터 조회
response = requests.get(f"{BASE_URL}/api/data/twitter?limit=10")
data = response.json()
print(f"Found {data['count']} tweets")

# 4. 감정 분석 결과 조회
response = requests.get(
    f"{BASE_URL}/api/sentiment/twitter",
    params={
        "start_date": "2024-09-01",
        "end_date": "2024-10-01"
    }
)
sentiment = response.json()
print(f"Average sentiment: {sentiment['statistics']['average_score']}")
```

---

## JavaScript (Fetch API) 예제

```javascript
const BASE_URL = "http://localhost:5000";

// 1. 통계 조회
async function getStats() {
  const response = await fetch(`${BASE_URL}/api/stats`);
  const stats = await response.json();
  console.log(`Twitter posts: ${stats.twitter_posts}`);
}

// 2. 크롤링 시작
async function startCrawling(source) {
  const response = await fetch(`${BASE_URL}/api/crawl`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source })
  });
  const result = await response.json();
  console.log(result);
}

// 3. 데이터 조회
async function getData(source, limit = 10) {
  const response = await fetch(
    `${BASE_URL}/api/data/${source}?limit=${limit}`
  );
  const data = await response.json();
  console.log(`Found ${data.count} items`);
  return data.data;
}

// 4. 감정 분석 결과 조회
async function getSentiment(source, startDate, endDate) {
  const params = new URLSearchParams({
    start_date: startDate,
    end_date: endDate
  });
  const response = await fetch(
    `${BASE_URL}/api/sentiment/${source}?${params}`
  );
  const sentiment = await response.json();
  console.log(`Average: ${sentiment.statistics.average_score}`);
  return sentiment;
}
```

---

## 웹소켓 (향후 지원 예정)

실시간 크롤링 상태 업데이트를 위한 웹소켓 지원이 계획되어 있습니다.

---

## CORS 설정

현재 모든 origin에서 접근 가능하도록 설정되어 있습니다. 프로덕션 환경에서는 특정 origin만 허용하도록 변경해야 합니다.

```python
# app.py
CORS(app, origins=["http://localhost:3000"])
```
