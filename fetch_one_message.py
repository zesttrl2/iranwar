import asyncio
from web_fetcher import WebFetcher

async def main():
    fetcher = WebFetcher()
    await fetcher.start()
    
    print("[INFO] 开始抓取消息...")
    new_messages = await fetcher.fetch_messages(limit=5)
    
    print(f"\n[INFO] 抓取完成，共 {len(new_messages)} 条新消息")
    
    for msg in new_messages:
        print(f"\nID: {msg['telegram_id']}")
        print(f"时间: {msg['created_at']}")
        print(f"译文: {msg['translated_text'][:100]}...")

if __name__ == '__main__':
    asyncio.run(main())
