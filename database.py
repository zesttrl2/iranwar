import sqlite3
import hashlib
import time
import json
from datetime import datetime, timedelta
from config import Config

def get_db(timeout=30.0):
    conn = sqlite3.connect(Config.DATABASE_PATH, timeout=timeout)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE,
            original_text TEXT,
            translated_text TEXT,
            media_type TEXT,
            media_path TEXT,
            media_list TEXT,
            created_at TIMESTAMP,
            is_new BOOLEAN DEFAULT 1,
            similar_count INTEGER DEFAULT 0,
            source TEXT DEFAULT 'WarFront Witness'
        )
    ''')
    
    try:
        c.execute('ALTER TABLE messages ADD COLUMN source TEXT DEFAULT "WarFront Witness"')
    except sqlite3.OperationalError:
        pass
    
    try:
        c.execute('ALTER TABLE messages ADD COLUMN media_list TEXT')
    except sqlite3.OperationalError:
        pass
    
    c.execute('''
        CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at)
    ''')
    
    c.execute('''
        CREATE INDEX IF NOT EXISTS idx_messages_telegram_id ON messages(telegram_id)
    ''')
    
    conn.commit()
    conn.close()

def serialize_media_list(media_list):
    if not media_list:
        return None
    return json.dumps(media_list)

def deserialize_media_list(media_list_str):
    if not media_list_str:
        return []
    try:
        return json.loads(media_list_str)
    except:
        return []

def _execute_with_retry(func, max_retries=3, retry_delay=0.5):
    for i in range(max_retries):
        try:
            return func()
        except sqlite3.OperationalError as e:
            if 'database is locked' in str(e) and i < max_retries - 1:
                print(f"[WARNING] 数据库锁定，重试 ({i+1}/{max_retries})...")
                time.sleep(retry_delay)
            else:
                raise
    return None

def message_exists(telegram_id, source):
    def _check():
        conn = get_db()
        try:
            c = conn.cursor()
            c.execute('SELECT id FROM messages WHERE telegram_id = ? AND source = ?', (telegram_id, source))
            result = c.fetchone()
            return result is not None
        finally:
            conn.close()
    return _execute_with_retry(_check)

def add_message(telegram_id, original_text, translated_text, media_type, media_path, media_list, created_at, source='WarFront Witness'):
    def _add():
        conn = get_db()
        try:
            c = conn.cursor()
            media_list_str = serialize_media_list(media_list)
            c.execute('''
                INSERT INTO messages (telegram_id, original_text, translated_text, media_type, media_path, media_list, created_at, is_new, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
            ''', (telegram_id, original_text, translated_text, media_type, media_path, media_list_str, created_at, source))
            message_id = c.lastrowid
            conn.commit()
            return message_id
        finally:
            conn.close()
    return _execute_with_retry(_add)

def get_messages(limit=50):
    def _get():
        conn = get_db()
        try:
            c = conn.cursor()
            c.execute('''
                SELECT * FROM messages 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            return c.fetchall()
        finally:
            conn.close()
    return _execute_with_retry(_get)

def get_all_messages():
    def _get():
        conn = get_db()
        try:
            c = conn.cursor()
            c.execute('SELECT * FROM messages ORDER BY created_at DESC')
            return c.fetchall()
        finally:
            conn.close()
    return _execute_with_retry(_get)

def get_message_by_id(message_id):
    def _get():
        conn = get_db()
        try:
            c = conn.cursor()
            c.execute('SELECT * FROM messages WHERE id = ?', (message_id,))
            return c.fetchone()
        finally:
            conn.close()
    return _execute_with_retry(_get)

def mark_as_old(message_id):
    def _update():
        conn = get_db()
        try:
            c = conn.cursor()
            c.execute('UPDATE messages SET is_new = 0 WHERE id = ?', (message_id,))
            conn.commit()
        finally:
            conn.close()
    return _execute_with_retry(_update)

def update_similar_count(message_id, count):
    def _update():
        conn = get_db()
        try:
            c = conn.cursor()
            c.execute('UPDATE messages SET similar_count = ? WHERE id = ?', (count, message_id))
            conn.commit()
        finally:
            conn.close()
    return _execute_with_retry(_update)

def get_similar_messages(text, created_at, source):
    def _get():
        conn = get_db()
        try:
            c = conn.cursor()
            
            time_window = timedelta(hours=Config.SIMILAR_WINDOW)
            start_time = (created_at - time_window).strftime('%Y-%m-%d %H:%M:%S')
            end_time = (created_at + time_window).strftime('%Y-%m-%d %H:%M:%S')
            
            c.execute('''
                SELECT * FROM messages 
                WHERE created_at BETWEEN ? AND ?
                AND source != ?
                ORDER BY created_at DESC
            ''', (start_time, end_time, source))
            
            similar_messages = []
            for msg in c.fetchall():
                if calculate_similarity(text, msg['original_text']) > 0.6:
                    similar_messages.append(msg)
            
            return similar_messages
        finally:
            conn.close()
    return _execute_with_retry(_get) or []

def calculate_similarity(text1, text2):
    if not text1 or not text2:
        return 0.0
    
    hash1 = hashlib.md5(text1.encode()).hexdigest()
    hash2 = hashlib.md5(text2.encode()).hexdigest()
    
    if hash1 == hash2:
        return 1.0
    
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1 & words2
    union = words1 | words2
    
    return len(intersection) / len(union)
