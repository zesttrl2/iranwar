import os
import requests
from datetime import datetime
from config import Config
from database import message_exists, add_message, get_similar_messages, update_similar_count
from translator import BaiduTranslator

class TelegramFetcher:
    def __init__(self):
        self.bot_token = Config.TELEGRAM_BOT_TOKEN
        self.channel_username = Config.TELEGRAM_CHANNEL_USERNAME
        self.media_path = Config.MEDIA_PATH
        self.translator = BaiduTranslator()
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
        self.offset = 0
        
        os.makedirs(self.media_path, exist_ok=True)
    
    async def start(self):
        print(f"Telegram Bot已启动，监控频道: {self.channel_username}")
    
    async def fetch_messages(self, limit=100):
        new_messages = []
        
        try:
            updates = self._get_updates()
            messages = self._process_updates(updates)
            
            for msg in messages:
                if not msg.get('message_id') or message_exists(msg['message_id']):
                    continue
                
                original_text = msg.get('text', '') or msg.get('caption', '')
                translated_text = ''
                media_type = None
                media_file_path = None
                
                if original_text:
                    translated_text = self.translator.translate(original_text)
                
                if 'photo' in msg:
                    media_type, media_file_path = await self._download_photo(msg)
                elif 'video' in msg:
                    media_type, media_file_path = await self._download_video(msg)
                
                created_at = datetime.fromtimestamp(msg['date']).strftime('%Y-%m-%d %H:%M:%S')
                message_id = add_message(
                    msg['message_id'],
                    original_text,
                    translated_text,
                    media_type,
                    media_file_path,
                    created_at
                )
                
                similar_messages = get_similar_messages(original_text, datetime.fromtimestamp(msg['date']))
                similar_count = len(similar_messages)
                update_similar_count(message_id, similar_count)
                
                new_messages.append({
                    'id': message_id,
                    'telegram_id': msg['message_id'],
                    'original_text': original_text,
                    'translated_text': translated_text,
                    'media_type': media_type,
                    'media_path': media_file_path,
                    'created_at': created_at,
                    'is_new': True,
                    'similar_count': similar_count
                })
                
                print(f"已处理新消息: {msg['message_id']}")
            
        except Exception as e:
            print(f"获取Telegram消息时出错: {e}")
        
        return new_messages
    
    def _get_updates(self):
        params = {'limit': 100, 'offset': self.offset}
        
        response = requests.get(f"{self.base_url}/getUpdates", params=params, timeout=10)
        result = response.json().get('result', [])
        
        if result:
            self.offset = result[-1]['update_id'] + 1
        
        return result
    
    def _process_updates(self, updates):
        messages = []
        for update in updates:
            if 'message' in update:
                msg = update['message']
                chat = msg.get('chat', {})
                # 检查是否来自目标频道
                if chat.get('username') == self.channel_username.lstrip('@'):
                    messages.append(msg)
        return messages
    
    async def _download_photo(self, msg):
        try:
            photo = msg['photo'][-1]  # 最大尺寸的照片
            file_id = photo['file_id']
            file_path = self._get_file_path(file_id)
            
            if file_path:
                media_type = 'photo'
                file_name = f"photo_{msg['message_id']}.jpg"
                save_path = os.path.join(self.media_path, file_name)
                
                self._download_file(file_path, save_path)
                return media_type, save_path
            
            return None, None
        except Exception as e:
            print(f"下载照片时出错: {e}")
            return None, None
    
    async def _download_video(self, msg):
        try:
            video = msg['video']
            file_id = video['file_id']
            file_path = self._get_file_path(file_id)
            
            if file_path:
                media_type = 'video'
                file_name = f"video_{msg['message_id']}.mp4"
                save_path = os.path.join(self.media_path, file_name)
                
                self._download_file(file_path, save_path)
                return media_type, save_path
            
            return None, None
        except Exception as e:
            print(f"下载视频时出错: {e}")
            return None, None
    
    def _get_file_path(self, file_id):
        response = requests.get(f"{self.base_url}/getFile", params={'file_id': file_id}, timeout=10)
        result = response.json()
        if result.get('ok'):
            return result['result']['file_path']
        return None
    
    def _download_file(self, file_path, save_path):
        file_url = f"https://api.telegram.org/file/bot{self.bot_token}/{file_path}"
        response = requests.get(file_url, timeout=30)
        with open(save_path, 'wb') as f:
            f.write(response.content)
    
    async def stop(self):
        print("Telegram Bot已停止")
