#!/usr/bin/env python3
"""
简单的HTTP服务器，用于提供 ai_news_viewer.html 和 ai_news_data.json
支持外部访问
"""

import http.server
import socketserver
import os
import webbrowser

PORT = 8080
IP = "86.53.111.48"
HTML_FILE = "ai_news_viewer.html"
DATA_FILE = "ai_news_data.json"

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def end_headers(self):
        # 添加CORS头部
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

    def do_GET(self):
        # 根路径重定向到 ai_news_viewer.html
        if self.path == '/' or self.path == '/index.html':
            self.path = '/' + HTML_FILE
        
        # 检查文件是否存在
        if not os.path.exists(os.path.join(os.getcwd(), self.path.lstrip('/'))):
            self.send_error(404, f"File not found: {self.path}")
            return
        
        return super().do_GET()

def check_files():
    """检查必需的文件是否存在"""
    missing = []
    
    if not os.path.exists(HTML_FILE):
        missing.append(HTML_FILE)
    
    if not os.path.exists(DATA_FILE):
        missing.append(DATA_FILE)
    
    if missing:
        print("❌ 错误: 缺少必需文件:")
        for file in missing:
            print(f"   - {file}")
        print(f"\n提示: 请先运行 'python3 fetch_news.py' 获取新闻数据")
        return False
    
    return True

def main():
    if not check_files():
        return

    access_url = f"http://{IP}:{PORT}"
    local_url = f"http://localhost:{PORT}"
    
    try:
        # 监听所有网络接口 (0.0.0.0) 以支持外部访问
        with socketserver.TCPServer(("0.0.0.0", PORT), CustomHandler) as httpd:
            # 允许地址重用
            httpd.allow_reuse_address = True
            
            print(f"🚀 新闻查看器服务器启动成功！")
            print(f"🌐 远程访问地址: {access_url}")
            print(f"🌐 本地访问地址: {local_url}")
            print(f"📁 HTML文件: {HTML_FILE}")
            print(f"📊 数据文件: {DATA_FILE}")
            print(f"\n按 Ctrl+C 停止服务器\n")
            
            # 直接在浏览器中打开访问地址
            try:
                webbrowser.open(access_url)
                print(f"✅ 已自动打开浏览器: {access_url}")
            except Exception as e:
                print(f"⚠️  无法自动打开浏览器，请手动访问: {access_url}")
            
            httpd.serve_forever()
            
    except OSError as e:
        if e.errno == 98:  # Address already in use
            print(f"❌ 端口 {PORT} 已被占用")
            print(f"   请尝试关闭占用该端口的程序")
        else:
            print(f"❌ 服务器启动失败: {e}")
    except KeyboardInterrupt:
        print("\n\n🛑 服务器已停止")
    except Exception as e:
        print(f"❌ 服务器错误: {e}")

if __name__ == "__main__":
    main()
