import sqlite3
from config import Config

# 删除旧消息79280
conn = sqlite3.connect(Config.DATABASE_PATH)
c = conn.cursor()
c.execute('DELETE FROM messages WHERE telegram_id = 79280')
conn.commit()
conn.close()

print("已删除消息 79280")
print("现在重新运行抓取程序来获取最新内容")
