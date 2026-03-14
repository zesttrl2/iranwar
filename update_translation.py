import sqlite3
from config import Config
from translator import BaiduTranslator

conn = sqlite3.connect(Config.DATABASE_PATH)
c = conn.cursor()

# 获取消息79278
c.execute('SELECT id, original_text FROM messages WHERE telegram_id = 79278')
result = c.fetchone()

if result:
    msg_id, original_text = result
    print(f"找到消息 ID: {msg_id}")
    print()
    print("原文:")
    print(original_text)
    print()
    
    # 翻译
    translator = BaiduTranslator()
    translated_text = translator.translate(original_text)
    print()
    print("译文:")
    print(translated_text)
    print()
    
    # 更新数据库
    c.execute('UPDATE messages SET translated_text = ? WHERE id = ?', (translated_text, msg_id))
    conn.commit()
    print("翻译已更新到数据库！")
else:
    print("未找到消息 79278")

conn.close()
