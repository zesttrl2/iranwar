import sqlite3
from config import Config
import asyncio
from web_fetcher import WebFetcher

# 删除旧消息79280
conn = sqlite3.connect(Config.DATABASE_PATH)
c = conn.cursor()
c.execute('DELETE FROM messages WHERE telegram_id = 79280')
conn.commit()
conn.close()

print("已删除消息 79280")
print("正在重新抓取...\n")

async def fetch():
    fetcher = WebFetcher()
    await fetcher.start()
    new_messages = await fetcher.fetch_messages(limit=50)
    print(f"\n抓取完成，共 {len(new_messages)} 条新消息")
    
    for msg in new_messages:
        if msg['telegram_id'] == 79280:
            print(f"\n=== 重新抓取的消息79280 ===")
            print(f"原文: {msg['original_text']}")
            print(f"\n译文: {msg['translated_text']}")

asyncio.run(fetch())
