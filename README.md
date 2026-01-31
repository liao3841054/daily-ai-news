# Daily AI News Skill

获取全球最新AI新闻，支持自定义主题，提供现代化网页查看器。

**GitHub Repository**: https://github.com/liao3841054/daily-ai-news

## 快速开始

### 1. 获取新闻

```bash
# 获取AI新闻（默认主题）
python3 fetch_news.py

# 获取自定义主题的新闻
python3 fetch_news.py -t "Bitcoin OR cryptocurrency"

# 获取最近3天的新闻
python3 fetch_news.py -d 3

# 查看帮助
python3 fetch_news.py --help
```

### 2. 查看新闻

```bash
# 启动网页服务器（自动在浏览器打开）
python3 server.py
```

服务器会自动在浏览器中打开: **http://86.53.111.48:8080**

此地址支持外部访问。

## 功能特性

- ✅ 支持自定义搜索主题
- ✅ 从多个API获取新闻（NewsAPI + GNewsAPI）
- ✅ 自动去重和合并数据
- ✅ 保留历史记录（最多200篇文章）
- ✅ 现代化的网页查看器
- ✅ 支持搜索和主题过滤
- ✅ 响应式设计，支持移动端

## 数据结构

所有新闻数据保存在 `ai_news_data.json` 文件中，格式如下：

```json
{
  "fetched_at": "2026-01-31T03:52:18.530376",
  "total_articles": 31,
  "articles": [
    {
      "id": "fdbe48e365a4",
      "title": "新闻标题",
      "description": "新闻描述",
      "url": "新闻链接",
      "imageUrl": "图片链接",
      "publishedAt": "发布时间",
      "source": "新闻来源",
      "api_source": "NewsAPI",
      "topic": "搜索主题"
    }
  ]
}
```

## 文件说明

- `fetch_news.py` - 新闻抓取脚本（支持命令行参数）
- `server.py` - 简单的HTTP服务器
- `ai_news_viewer.html` - 新闻查看器网页
- `ai_news_data.json` - 新闻数据文件
- `AGENTS.md` - 代码风格指南
- `SKILL.md` - Skill说明文档

## 网页查看器特性

- 🎨 美观的渐变背景设计
- 🔍 实时搜索功能
- 🏷️ 按主题过滤新闻
- 📱 响应式布局
- 🖼️ 新闻图片展示
- 🔄 一键刷新数据
- 📊 显示统计信息

## API限制

- NewsAPI: 每日1,000次调用
- GNewsAPI: 每日100次调用

建议合理安排抓取频率，避免超出API限制。
