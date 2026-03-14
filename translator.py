import requests
import hashlib
import random
from config import Config

class BaiduTranslator:
    def __init__(self):
        self.app_id = Config.BAIDU_APP_ID
        self.secret_key = Config.BAIDU_SECRET_KEY
        self.api_url = 'https://fanyi-api.baidu.com/api/trans/vip/translate'
    
    def translate(self, text, from_lang='auto', to_lang='zh'):
        if not text or not text.strip():
            print("[INFO] 翻译跳过：文本为空")
            return ''
        
        # 把换行符替换成空格，避免百度翻译只翻译第一行
        text = text.replace('\n', ' ')
        
        print(f"[INFO] 翻译开始 - 原文长度: {len(text)} 字符")
        print(f"[INFO] 翻译原文预览: {text[:50]}...")
        
        salt = str(random.randint(32768, 65536))
        sign = self._make_sign(text, salt)
        
        params = {
            'q': text,
            'from': from_lang,
            'to': to_lang,
            'appid': self.app_id,
            'salt': salt,
            'sign': sign
        }
        
        try:
            print("[INFO] 正在调用百度翻译API...")
            response = requests.post(self.api_url, data=params, timeout=10)
            result = response.json()
            
            if 'trans_result' in result:
                translated = result['trans_result'][0]['dst']
                print(f"[INFO] 翻译成功 - 译文长度: {len(translated)} 字符")
                print(f"[INFO] 翻译译文预览: {translated[:50]}...")
                return translated
            else:
                print(f"[ERROR] 翻译API返回错误: {result}")
                return text
        except Exception as e:
            print(f"[ERROR] 翻译请求异常: {e}")
            import traceback
            traceback.print_exc()
            return text
    
    def _make_sign(self, text, salt):
        sign_str = self.app_id + text + salt + self.secret_key
        sign = hashlib.md5(sign_str.encode('utf-8')).hexdigest()
        return sign
