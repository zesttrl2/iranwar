import sqlite3
from config import Config
from translator import BaiduTranslator

conn = sqlite3.connect(Config.DATABASE_PATH)
c = conn.cursor()

# 获取所有消息
c.execute('SELECT id, telegram_id, original_text FROM messages ORDER BY created_at DESC')
results = c.fetchall()

translator = BaiduTranslator()

print(f"共有 {len(results)} 条消息需要检查\n")

updated_count = 0
for msg_id, telegram_id, original_text in results:
    if original_text and '\n' in original_text:
        print(f"更新消息 ID: {telegram_id}...")
        translated_text = translator.translate(original_text)
        c.execute('UPDATE messages SET translated_text = ? WHERE id = ?', (translated_text, msg_id))
        updated_count += 1
        print(f"  已更新\n")

conn.commit()
conn.close()

print(f"\n完成！共更新了 {updated_count} 条消息的翻译")
