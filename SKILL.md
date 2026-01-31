---
name: daily-ai-news
description: 获取全球最新AI新闻信息，从NewsAPI和GNewsAPI获取并生成网页查看器
metadata: {"version": "2.0.0", "author": "Assistant", "license": "MIT"}
---


## 功能

1. 获取指定主题的最新新闻（默认AI相关）
2. 支持自定义搜索主题
3. 保存为JSON格式的数据文件
4. 提供现代化的网页查看器
5. 支持搜索和主题过滤

## 使用方法

### 获取新闻

```bash
# 获取AI新闻（默认）
python3 fetch_news.py

# 获取指定主题的新闻
python3 fetch_news.py -t "Bitcoin OR cryptocurrency"

# 获取最近3天的新闻
python3 fetch_news.py -d 3

# 替换现有数据（不合并）
python3 fetch_news.py -r
```

### 查看新闻

```bash
# 启动网页服务器
python3 server.py
```

然后访问 http://localhost:8080 查看新闻。

## 文件结构

- `fetch_news.py` - 新闻抓取脚本
- `server.py` - 网页服务器
- `ai_news_data.json` - 新闻数据文件
- `ai_news_viewer.html` - 网页查看器
