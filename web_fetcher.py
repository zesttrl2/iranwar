import os
import re
import requests
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from config import Config
from database import message_exists, add_message, get_similar_messages, update_similar_count
from translator import BaiduTranslator

class WebFetcher:
    def __init__(self, channel_username=None, channel_name=None):
        if channel_username:
            self.channel_username = channel_username
            self.channel_name = channel_name
        else:
            self.channel_username = Config.TELEGRAM_CHANNELS[0]['username']
            self.channel_name = Config.TELEGRAM_CHANNELS[0]['name']
        
        self.channel_url = f"https://t.me/s/{self.channel_username.lstrip('@')}"
        self.media_path = Config.MEDIA_PATH
        self.translator = BaiduTranslator()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        os.makedirs(self.media_path, exist_ok=True)
    
    async def start(self):
        print(f"[INFO] 网页爬虫已启动，监控频道: {self.channel_url}")
    
    async def fetch_messages(self, limit=100):
        new_messages = []
        
        try:
            print(f"[INFO] 正在访问频道 [{self.channel_name}]: {self.channel_url}")
            response = self.session.get(self.channel_url, timeout=10)
            print(f"[INFO] 网页状态码: {response.status_code}")
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            print(f"[INFO] 开始提取消息...")
            messages = self._extract_messages(soup, limit)
            print(f"[INFO] 提取到 {len(messages)} 条消息")
            
            time_window = timedelta(hours=Config.FETCH_TIME_WINDOW)
            now = datetime.now()
            
            for i, msg in enumerate(messages):
                message_id = msg['id']
                print(f"[INFO] 处理消息 [{self.channel_name}] {i+1}/{len(messages)} - ID: {message_id}")
                
                msg_date = datetime.strptime(msg['date'], '%Y-%m-%d %H:%M:%S')
                if now - msg_date > time_window:
                    print(f"[INFO] 消息 {message_id} 超出{Config.FETCH_TIME_WINDOW}小时时间窗，跳过")
                    continue
                
                if message_exists(message_id, self.channel_name):
                    print(f"[INFO] 消息 {message_id} 已存在，跳过")
                    continue
                
                original_text = msg['text']
                translated_text = ''
                media_type = None
                media_file_path = None
                saved_media_list = []
                
                if original_text:
                    original_text = self._remove_emojis(original_text)
                    print(f"[INFO] 开始翻译 (原文长度: {len(original_text)})")
                    translated_text = self.translator.translate(original_text)
                    print(f"[INFO] 翻译完成")
                
                media_list = msg.get('media_list', [])
                for j, media_item in enumerate(media_list):
                    m_type = media_item['media_type']
                    m_url = media_item['media_url']
                    should_fetch = False
                    
                    if m_type == 'photo' and Config.FETCH_PHOTOS:
                        should_fetch = True
                        print(f"[INFO] 开始下载图片文件 {j+1}/{len(media_list)}...")
                    elif m_type == 'video' and Config.FETCH_VIDEOS:
                        should_fetch = True
                        print(f"[INFO] 开始下载视频文件 {j+1}/{len(media_list)}...")
                    else:
                        print(f"[INFO] 跳过媒体下载（配置禁用）: {m_type}")
                    
                    if should_fetch:
                        download_msg = {
                            'id': f"{self.channel_username.lstrip('@')}_{message_id}_{j}",
                            'media_url': m_url,
                            'media_type': m_type
                        }
                        d_type, d_path = await self._download_media(download_msg)
                        if d_path:
                            saved_media_list.append({
                                'media_type': d_type,
                                'media_path': d_path
                            })
                            if j == 0:
                                media_type = d_type
                                media_file_path = d_path
                            print(f"[INFO] 媒体下载完成: {d_path}")
                
                created_at = msg['date']
                source = self.channel_name
                
                print(f"[INFO] 保存消息到数据库...")
                db_message_id = add_message(
                    message_id,
                    original_text,
                    translated_text,
                    media_type,
                    media_file_path,
                    saved_media_list,
                    created_at,
                    source
                )
                
                print(f"[INFO] 检查相似消息...")
                similar_messages = get_similar_messages(
                    original_text, 
                    datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S'),
                    source
                )
                similar_count = len(similar_messages)
                update_similar_count(db_message_id, similar_count)
                print(f"[INFO] 发现 {similar_count} 条相似消息")
                
                new_messages.append({
                    'id': db_message_id,
                    'telegram_id': message_id,
                    'original_text': original_text,
                    'translated_text': translated_text,
                    'media_type': media_type,
                    'media_path': media_file_path,
                    'media_list': saved_media_list,
                    'created_at': created_at,
                    'is_new': True,
                    'similar_count': similar_count,
                    'source': source
                })
                
                print(f"[INFO] 已处理新消息 [{self.channel_name}]: {message_id}\n")
            
        except Exception as e:
            print(f"[ERROR] 获取网页消息时出错 [{self.channel_name}]: {e}")
            import traceback
            traceback.print_exc()
        
        return new_messages
    
    def _remove_emojis(self, text):
        emoji_pattern = re.compile("["
            u"\U0001F600-\U0001F64F"
            u"\U0001F300-\U0001F5FF"
            u"\U0001F680-\U0001F6FF"
            u"\U0001F1E0-\U0001F1FF"
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            "]+", flags=re.UNICODE)
        return emoji_pattern.sub(r'', text)
    
    def _extract_messages(self, soup, limit):
        messages = []
        
        message_containers = soup.find_all('div', class_='tgme_widget_message')
        print(f"[INFO] 找到 {len(message_containers)} 个消息容器")
        
        for i, container in enumerate(message_containers[:limit]):
            message = {}
            
            msg_id = container.get('data-post')
            if msg_id:
                message['id'] = int(msg_id.split('/')[-1])
            else:
                message['id'] = i
            
            time_element = container.find('time', class_='time')
            if time_element and time_element.get('datetime'):
                dt = datetime.fromisoformat(time_element['datetime'].replace('Z', '+00:00'))
                dt_local = dt.astimezone()
                message['date'] = dt_local.strftime('%Y-%m-%d %H:%M:%S')
            else:
                message['date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            text_element = container.find('div', class_='js-message_text')
            if not text_element:
                text_element = container.find('div', class_='tgme_widget_message_text')
            if text_element:
                message['text'] = text_element.get_text(separator='\n', strip=True)
            else:
                message['text'] = ''
            
            media_list = []
            seen_urls = set()
            
            photo_links = container.find_all('a', class_='tgme_widget_message_photo_wrap')
            for photo_link in photo_links:
                if photo_link and photo_link.get('href'):
                    url = photo_link['href']
                    if url not in seen_urls:
                        seen_urls.add(url)
                        media_list.append({
                            'media_url': url,
                            'media_type': 'photo'
                        })
                        print(f"[INFO] 找到照片: {url}")
            
            video_elements = container.find_all('video')
            for video_element in video_elements:
                if video_element and video_element.get('src'):
                    url = video_element['src']
                    if url not in seen_urls:
                        seen_urls.add(url)
                        media_list.append({
                            'media_url': url,
                            'media_type': 'video'
                        })
                        print(f"[INFO] 找到视频: {url}")
            
            if not media_list:
                video_thumbs = container.find_all('i', class_='tgme_widget_message_video_thumb')
                for video_thumb in video_thumbs:
                    if video_thumb and video_thumb.get('style'):
                        style = video_thumb.get('style')
                        import re
                        url_match = re.search(r'url\([\'"]?([^\'"]+)[\'"]?\)', style)
                        if url_match:
                            url = url_match.group(1)
                            if url not in seen_urls:
                                seen_urls.add(url)
                                media_list.append({
                                    'media_url': url,
                                    'media_type': 'photo'
                                })
                                print(f"[INFO] 找到视频缩略图: {url}")
            
            message['media_list'] = media_list
            
            if message['text'] or media_list:
                messages.append(message)
        
        return messages
    
    def _extract_photo_url_from_page(self, photo_url):
        try:
            print(f"[INFO] 从页面提取照片URL: {photo_url}")
            response = self.session.get(photo_url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            og_image = soup.find('meta', property='og:image')
            if og_image and og_image.get('content'):
                print(f"[INFO] 找到真实照片URL: {og_image['content']}")
                return og_image['content']
            
            print(f"[WARNING] 无法从页面提取照片URL")
            return None
        except Exception as e:
            print(f"[ERROR] 提取照片URL时出错: {e}")
            return None
    
    async def _download_media(self, msg):
        try:
            media_url = msg['media_url']
            media_type = msg['media_type']
            
            if media_type == 'photo':
                file_name = f"photo_{msg['id']}.jpg"
                if 't.me/' in media_url and '/s/' not in media_url:
                    real_photo_url = self._extract_photo_url_from_page(media_url)
                    if real_photo_url:
                        media_url = real_photo_url
                    else:
                        print(f"[WARNING] 无法获取真实照片URL，跳过下载")
                        return None, None
            else:
                file_name = f"video_{msg['id']}.mp4"
            
            save_path = os.path.join(self.media_path, file_name)
            
            print(f"[INFO] 正在下载媒体文件: {media_url}")
            response = self.session.get(media_url, timeout=30)
            
            with open(save_path, 'wb') as f:
                f.write(response.content)
            
            print(f"[INFO] 媒体文件已保存: {file_name}")
            
            return media_type, file_name
        except Exception as e:
            print(f"[ERROR] 下载媒体文件时出错: {e}")
            import traceback
            traceback.print_exc()
            return None, None
    
    async def stop(self):
        print("[INFO] 网页爬虫已停止")
