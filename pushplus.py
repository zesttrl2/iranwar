import requests
from config import Config
from database import get_messages, deserialize_media_list

class PushPlusNotifier:
    def __init__(self):
        self.token = Config.PUSHPLUS_TOKEN
        self.api_url = 'https://www.pushplus.plus/send'
    
    def send_recent_messages(self):
        print("[INFO] 从数据库获取最近30条消息...")
        messages = get_messages(limit=30)
        
        if not messages:
            print("[INFO] 推送跳过：没有消息需要推送")
            return False
        
        new_count = sum(1 for msg in messages if dict(msg)['is_new'])
        
        print(f"[INFO] 推送开始 - 准备推送 {len(messages)} 条消息（其中 {new_count} 条新消息）")
        
        content = self._format_messages_from_db(messages)
        print(f"[INFO] 推送内容已格式化，长度: {len(content)} 字符")
        
        data = {
            'token': self.token,
            'title': f'伊朗战争 {new_count} 条新消息',
            'content': content,
            'template': 'html'
        }
        
        try:
            print("[INFO] 正在调用PushPlus API...")
            response = requests.post(self.api_url, json=data, timeout=10)
            result = response.json()
            
            if result.get('code') == 200:
                print("[INFO] ✅ PushPlus推送成功")
                return True
            else:
                print(f"[ERROR] ❌ PushPlus推送失败: {result}")
                return False
        except Exception as e:
            print(f"[ERROR] ❌ PushPlus推送异常: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _format_messages_from_db(self, messages):
        html_parts = []
        base_url = Config.SERVER_DOMAIN
        
        html_parts.append('<div style="font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, \'Helvetica Neue\', Arial, sans-serif; background: #f5f5f5; min-height: 100vh; padding: 20px;">')
        html_parts.append('<div style="max-width: 900px; margin: 0 auto;">')
        
        html_parts.append('<div style="position: relative;">')
        html_parts.append('<div style="position: absolute; left: 30px; top: 0; bottom: 0; width: 2px; background: #ddd;"></div>')
        
        for i, msg in enumerate(messages):
            msg_dict = dict(msg)
            created_time = msg_dict['created_at'].split(' ')[1][:5]
            translated_text = msg_dict.get('translated_text', '')
            media_list = deserialize_media_list(msg_dict.get('media_list'))
            msg_id = msg_dict['id']
            
            photo_count = 0
            video_count = 0
            for media in media_list:
                if media.get('media_type') == 'photo':
                    photo_count += 1
                elif media.get('media_type') == 'video':
                    video_count += 1
            
            html_parts.append('<div style="position: relative; margin-bottom: 12px; margin-left: 45px;">')
            
            html_parts.append(f'<div style="position: absolute; left: -48px; top: 12px; width: 35px; text-align: right;">')
            html_parts.append(f'<div style="font-size: 13px; color: #666; font-weight: 500;">{created_time}</div>')
            if msg_dict['is_new']:
                html_parts.append(f'<div style="font-size: 11px; color: #ea4335; font-weight: bold; margin-top: 2px;">新</div>')
            html_parts.append('</div>')
            
            html_parts.append('<div style="background: white; border-radius: 8px; padding: 12px 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.1);">')
            
            html_parts.append('<div style="display: flex; align-items: flex-start; gap: 8px;">')
            
            html_parts.append(f'<a href="{base_url}/message/{msg_id}" style="flex: 1; font-size: 15px; color: #1a73e8; font-weight: 500; line-height: 1.4; text-decoration: none;">')
            html_parts.append(translated_text)
            html_parts.append('</a>')
            
            html_parts.append('</div>')
            
            html_parts.append('<div style="display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #999; margin-top: 12px;">')
            
            source = msg_dict.get('source', 'WarFront Witness')
            html_parts.append(f'<span>📢 {source}')
            
            if photo_count > 0 or video_count > 0:
                html_parts.append(' ')
                if photo_count > 0:
                    html_parts.append(f'🖼️×{photo_count}')
                if photo_count > 0 and video_count > 0:
                    html_parts.append(' ')
                if video_count > 0:
                    html_parts.append(f'🎬×{video_count}')
            
            html_parts.append('</span>')
            
            if msg_dict.get('similar_count', 0) > 0:
                html_parts.append(f'<span style="background: #f1f3f4; padding: 4px 10px; border-radius: 4px; color: #666;">📊 {msg_dict["similar_count"]} 条相似</span>')
            
            html_parts.append('</div>')
            
            html_parts.append('</div>')
            html_parts.append('</div>')
        
        html_parts.append('</div>')
        
        if messages:
            last_msg_dict = dict(messages[-1])
            last_msg_id = last_msg_dict['id']
            html_parts.append(f'<div style="text-align: center; margin-top: 30px; padding-top: 20px; border-top: 2px solid #e0e0e0;">')
            html_parts.append(f'<a href="{base_url}" style="display: inline-block; padding: 12px 30px; background: #1a73e8; color: white; text-decoration: none; border-radius: 25px; font-weight: 500; font-size: 16px;">')
            html_parts.append('📜 查看历史信息')
            html_parts.append('</a>')
            html_parts.append('</div>')
        
        html_parts.append('</div>')
        html_parts.append('</div>')
        
        return ''.join(html_parts)
