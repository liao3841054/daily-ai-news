#!/usr/bin/env python3
"""
统一新闻抓取脚本
支持自定义主题，数据保存到 ai_news_data.json
"""

import requests
import json
import os
import sys
import argparse
from datetime import datetime, timedelta
import hashlib

# API配置
NEWSAPI_KEY = "d9d326f71a5f46acbeb22a1337091c76"
GNEWSAPI_KEY = "f1fefd0a38d2b14c2a6c9d94a021e750"
DEEPSEEK_API_KEY = "sk-3a4746f7dd4f4ffa855d49a22874948a"
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
DATA_FILE = "ai_news_data.json"

def get_articles_from_newsapi(query, date_from, max_results=10):
    """从NewsAPI获取文章"""
    articles = []
    try:
        newsapi_url = "https://newsapi.org/v2/everything"
        newsapi_params = {
            'q': query,
            'from': date_from,
            'sortBy': 'publishedAt',
            'apiKey': NEWSAPI_KEY,
            'pageSize': max_results,
            'language': 'en'
        }
        
        response = requests.get(newsapi_url, params=newsapi_params)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'ok':
                for article in data.get('articles', []):
                    adapted_article = {
                        'id': hashlib.md5((article.get('title', '') + article.get('url', '')).encode()).hexdigest()[:12],
                        'title': article.get('title', ''),
                        'description': article.get('description', ''),
                        'content': article.get('content', ''),
                        'url': article.get('url', ''),
                        'imageUrl': article.get('urlToImage', ''),
                        'publishedAt': article.get('publishedAt', ''),
                        'source': article.get('source', {}).get('name', 'Unknown Source'),
                        'api_source': 'NewsAPI',
                        'topic': query
                    }
                    articles.append(adapted_article)
    except Exception as e:
        print(f"❌ NewsAPI错误: {e}")
    
    return articles

def get_articles_from_gnewsapi(query, max_results=10):
    """从GNewsAPI获取文章"""
    articles = []
    try:
        gnewsapi_url = f"https://gnews.io/api/v4/search?q={query}&token={GNEWSAPI_KEY}&lang=en&country=US&max={max_results}"
        
        response = requests.get(gnewsapi_url)
        if response.status_code == 200:
            data = response.json()
            for article in data.get('articles', []):
                adapted_article = {
                    'id': hashlib.md5((article.get('title', '') + article.get('url', '')).encode()).hexdigest()[:12],
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'content': article.get('content', ''),
                    'url': article.get('url', ''),
                    'imageUrl': article.get('image', ''),
                    'publishedAt': article.get('publishedAt', ''),
                    'source': article.get('source', {}).get('name', 'Unknown Source'),
                    'api_source': 'GNewsAPI',
                    'topic': query
                }
                articles.append(adapted_article)
    except Exception as e:
        print(f"❌ GNewsAPI错误: {e}")
    
    return articles

def translate_to_chinese(text):
    """使用DeepSeek API翻译文本为中文"""
    if not text or not text.strip():
        return ""
    
    try:
        response = requests.post(
            DEEPSEEK_API_URL,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一个专业的翻译助手。请将以下英文文本翻译成中文，保持原文的专业性和准确性。"
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
                "stream": False
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            translated_text = data.get('choices', [{}])[0].get('message', {}).get('content', '')
            return translated_text.strip()
        else:
            print(f"❌ DeepSeek API错误: {response.status_code}")
            return ""
            
    except Exception as e:
        print(f"❌ 翻译失败: {e}")
        return ""

def translate_articles(articles):
    """批量翻译文章标题和描述"""
    total = len(articles)
    print(f"🔄 开始翻译 {total} 篇文章...")
    
    for i, article in enumerate(articles, 1):
        print(f"   翻译中 [{i}/{total}]: {article['title'][:50]}...")
        
        # 翻译标题
        if article.get('title'):
            article['title_zh'] = translate_to_chinese(article['title'])
        else:
            article['title_zh'] = ""
        
        # 翻译描述
        if article.get('description'):
            article['description_zh'] = translate_to_chinese(article['description'])
        else:
            article['description_zh'] = ""
        
        # 显示进度
        if i % 5 == 0:
            print(f"   已完成 {i}/{total}")
    
    print(f"✅ 翻译完成")
    return articles

def deduplicate_articles(articles):
    """去重文章"""
    seen = set()
    unique_articles = []
    for article in articles:
        identifier = (article['title'], article['url'])
        if identifier not in seen:
            seen.add(identifier)
            unique_articles.append(article)
    return unique_articles

def load_existing_data():
    """加载现有数据"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data
        except Exception as e:
            print(f"❌ 读取现有数据失败: {e}")
    return {'fetched_at': None, 'total_articles': 0, 'articles': []}

def save_data(data):
    """保存数据到文件"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ 数据已保存到 {DATA_FILE}")

def fetch_news(topic="AI OR artificial intelligence OR machine learning OR deep learning", days=1, replace=False):
    """获取新闻
    
    Args:
        topic: 搜索主题
        days: 搜索最近几天的新闻
        replace: 是否替换现有数据（False则合并）
    """
    print(f"🚀 正在获取关于 '{topic}' 的新闻...")
    
    # 计算日期范围
    date_from = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # 从两个API获取新闻
    all_articles = []
    all_articles.extend(get_articles_from_newsapi(topic, date_from, max_results=10))
    all_articles.extend(get_articles_from_gnewsapi(topic, max_results=10))
    
    if not all_articles:
        print("⚠️  未获取到任何新闻")
        return
    
    # 去重
    unique_articles = deduplicate_articles(all_articles)
    unique_articles.sort(key=lambda x: x.get('publishedAt', ''), reverse=True)
    
    print(f"📰 获取到 {len(unique_articles)} 篇文章（去重后）")
    
    # 加载现有数据
    if replace:
        existing_data = {
            'fetched_at': datetime.now().isoformat(),
            'total_articles': 0,
            'articles': []
        }
    else:
        existing_data = load_existing_data()
    
    # 翻译新获取的文章
    if replace:
        # 替换模式：翻译所有文章
        unique_articles = translate_articles(unique_articles)
    else:
        # 合并模式：只翻译新文章
        existing_ids = {article.get('id') for article in existing_data.get('articles', [])}
        new_articles = [a for a in unique_articles if a.get('id') not in existing_ids]
        
        if new_articles:
            print(f"📝 翻译新增的 {len(new_articles)} 篇文章...")
            new_articles = translate_articles(new_articles)
            # 更新unique_articles中的翻译
            article_dict = {a['id']: a for a in new_articles}
            for article in unique_articles:
                if article['id'] in article_dict:
                    article['title_zh'] = article_dict[article['id']].get('title_zh', '')
                    article['description_zh'] = article_dict[article['id']].get('description_zh', '')
    
    # 合并数据（如果不替换）
    if not replace and existing_data['articles']:
        # 合并新旧文章
        all_new_articles = unique_articles + existing_data['articles']
        
        # 去重
        seen_ids = set()
        final_articles = []
        for article in all_new_articles:
            article_id = article.get('id')
            if article_id and article_id not in seen_ids:
                seen_ids.add(article_id)
                final_articles.append(article)
        
        # 限制总数为200篇
        final_articles = final_articles[:200]
    else:
        final_articles = unique_articles
    
    # 更新数据
    existing_data['fetched_at'] = datetime.now().isoformat()
    existing_data['articles'] = final_articles
    existing_data['total_articles'] = len(final_articles)
    
    # 保存数据
    save_data(existing_data)
    
    # 统计信息
    topic_counts = {}
    for article in final_articles:
        topic = article.get('topic', 'unknown')
        topic_counts[topic] = topic_counts.get(topic, 0) + 1
    
    print(f"\n📊 统计信息:")
    print(f"   总文章数: {len(final_articles)}")
    for topic, count in topic_counts.items():
        print(f"   - {topic}: {count} 篇")

def main():
    parser = argparse.ArgumentParser(description='获取新闻并保存到 ai_news_data.json')
    parser.add_argument('-t', '--topic', type=str, 
                        default='AI OR artificial intelligence OR machine learning OR deep learning',
                        help='搜索主题（默认：AI相关）')
    parser.add_argument('-d', '--days', type=int, default=1,
                        help='搜索最近几天的新闻（默认：1天）')
    parser.add_argument('-r', '--replace', action='store_true',
                        help='替换现有数据而非合并')
    
    args = parser.parse_args()
    
    fetch_news(args.topic, args.days, args.replace)

if __name__ == "__main__":
    main()
