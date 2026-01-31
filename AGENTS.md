# AGENTS.md - Daily AI News Repository

This skill fetches AI news from NewsAPI and GNewsAPI, saves to ai_news_data.json, and provides a web viewer.

## Build/Test Commands

### Fetch News
```bash
# Fetch AI news (default topic: AI/ML)
python3 fetch_news.py

# Fetch news with custom topic
python3 fetch_news.py -t "Bitcoin OR cryptocurrency"

# Fetch news from last 3 days
python3 fetch_news.py -d 3

# Replace existing data instead of merging
python3 fetch_news.py -r
```

### Start Server
```bash
# Start web server for viewing news (auto-opens in browser)
python3 server.py
# Opens at http://86.53.111.48:8080
# Supports external access
```

### Testing
No formal test framework. Test by:
1. Running `fetch_news.py` and checking ai_news_data.json
2. Running `server.py` and accessing the web interface
3. Searching/filtering news in the web viewer

## Code Style Guidelines

### Python Files
- **Shebang**: `#!/usr/bin/env python3`
- **Imports**: Standard library first, then third-party
  ```python
  import requests, json, os, sys
  from datetime import datetime, timedelta
  import hashlib
  ```
- **Docstrings**: Chinese, after function def
  ```python
  def fetch_news(topic, days, replace):
      """获取新闻并保存到文件"""
  ```
- **File encoding**: Always `encoding='utf-8'`
  ```python
  with open(DATA_FILE, 'w', encoding='utf-8') as f:
      json.dump(data, f, ensure_ascii=False, indent=2)
  ```
- **Error handling**: Try-except with f-strings
  ```python
  try:
      response = requests.get(url)
  except Exception as e:
      print(f"❌ 错误: {e}")
  ```
- **String formatting**: Prefer f-strings
  ```python
  print(f"📰 获取到 {len(articles)} 篇文章")
  ```

### Naming Conventions
- Functions/Variables: snake_case (`fetch_news`, `all_articles`)
- Constants: UPPER_SNAKE_CASE (`PORT`, `NEWSAPI_KEY`, `DATA_FILE`)
- Classes: PascalCase (rare)

### Data Structures
```python
# JSON output with metadata
{
    'fetched_at': datetime.now().isoformat(),
    'total_articles': len(articles),
    'articles': [...]
}

# Article object
article = {
    'id': hashlib.md5(...).hexdigest()[:12],
    'title': '', 'description': '', 'url': '',
    'imageUrl': '', 'publishedAt': '', 'source': '',
    'api_source': 'NewsAPI',
    'topic': 'AI OR artificial intelligence'
}
```

### API Configuration
API keys are constants at module level:
```python
NEWSAPI_KEY = "d9d326f71a5f46acbeb22a1337091c76"
GNEWSAPI_KEY = "f1fefd0a38d2b14c2a6c9d94a021e750"
DATA_FILE = "ai_news_data.json"
```

### User Messages
Chinese with emoji for better UX:
```python
print(f"🚀 正在获取关于 '{topic}' 的新闻...")
print(f"❌ NewsAPI错误: {e}")
print(f"✅ 数据已保存到 {DATA_FILE}")
```

### HTML/JavaScript
- Use pure HTML/CSS/JavaScript (no frameworks)
- Responsive design with CSS Grid
- Clean, modern UI with gradients
- Chinese language interface
- Async/await for data fetching
- Escape HTML to prevent XSS

## Common Patterns

### API Fetching
```python
def fetch_from_api(url, params):
    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            return data.get('articles', [])
    except Exception as e:
        print(f"❌ 错误: {e}")
    return []
```

### Deduplication
```python
seen = set()
unique_articles = []
for article in all_articles:
    identifier = (article['title'], article['url'])
    if identifier not in seen:
        seen.add(identifier)
        unique_articles.append(article)
```

### Date Handling
```python
from datetime import datetime, timedelta
date_from = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
iso_time = datetime.now().isoformat()
```

### Merging Data
```python
# Load existing
existing_data = load_existing_data()

# Merge and deduplicate
all_articles = new_articles + existing_data['articles']
seen_ids = set()
final_articles = []
for article in all_articles:
    if article['id'] not in seen_ids:
        seen_ids.add(article['id'])
        final_articles.append(article)

# Limit to 200 articles
final_articles = final_articles[:200]
```
