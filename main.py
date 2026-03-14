import asyncio
import threading
import time
from datetime import datetime
from config import Config
from database import init_db, get_messages, mark_as_old
from web_fetcher import WebFetcher
from pushplus import PushPlusNotifier
from app import run_flask

async def main_loop():
    init_db()
    
    notifier = PushPlusNotifier()
    
    try:
        while True:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始检查新消息...")
            
            all_new_messages = []
            
            for channel in Config.TELEGRAM_CHANNELS:
                print(f"\n--- 处理频道: {channel['name']} ---")
                fetcher = WebFetcher(channel['username'], channel['name'])
                await fetcher.start()
                
                new_messages = await fetcher.fetch_messages(limit=100)
                all_new_messages.extend(new_messages)
                
                await fetcher.stop()
            
            if all_new_messages:
                print(f"\n总共发现 {len(all_new_messages)} 条新消息")
                
                notifier.send_recent_messages()
                
                for msg in all_new_messages:
                    mark_as_old(msg['id'])
            else:
                print("\n没有新消息")
            
            print(f"\n等待 {Config.FETCH_INTERVAL} 分钟后再次检查...")
            await asyncio.sleep(Config.FETCH_INTERVAL * 60)
            
    except KeyboardInterrupt:
        print("\n程序正在停止...")

def run_async():
    asyncio.run(main_loop())

if __name__ == "__main__":
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    print(f"Flask服务器已启动: http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    print("开始运行主程序...")
    
    run_async()
