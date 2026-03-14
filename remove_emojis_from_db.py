import sqlite3
import re
from config import Config

def remove_emojis(text):
    emoji_pattern = re.compile("["
        u"\U0001F600-\U0001F64F"
        u"\U0001F300-\U0001F5FF"
        u"\U0001F680-\U0001F6FF"
        u"\U0001F1E0-\U0001F1FF"
        u"\U00002702-\U000027B0"
        u"\U000024C2-\U0001F251"
        "]+", flags=re.UNICODE)
    return emoji_pattern.sub(r'', text)

conn = sqlite3.connect(Config.DATABASE_PATH)
c = conn.cursor()

# 获取所有消息
c.execute('SELECT id, telegram_id, original_text FROM messages ORDER BY created_at DESC')
results = c.fetchall()

updated_count = 0
for msg_id, telegram_id, original_text in results:
    if original_text:
        new_text = remove_emojis(original_text)
        if new_text != original_text:
            print(f"更新消息 ID: {telegram_id}...")
            c.execute('UPDATE messages SET original_text = ? WHERE id = ?', (new_text, msg_id))
            updated_count += 1
            print(f"  已更新\n")

conn.commit()
conn.close()

print(f"\n完成！共更新了 {updated_count} 条消息")
