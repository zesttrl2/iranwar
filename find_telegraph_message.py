import requests
from bs4 import BeautifulSoup
from config import Config

channel_url = f"https://t.me/s/{Config.TELEGRAM_CHANNEL_USERNAME.lstrip('@')}"

print(f"[INFO] 正在访问频道: {channel_url}")
response = requests.get(channel_url, timeout=10)
print(f"[INFO] 网页状态码: {response.status_code}")

soup = BeautifulSoup(response.text, 'html.parser')

message_containers = soup.find_all('div', class_='tgme_widget_message')

print(f"\n找到 {len(message_containers)} 个消息容器\n")

for i, container in enumerate(message_containers):
    text_element = container.find('div', class_='tgme_widget_message_text')
    text = text_element.get_text(separator='\n', strip=True) if text_element else ''
    
    if 'Telegraph' in text or 'telegraph' in text:
        print(f"=== 找到包含Telegraph的消息 (索引 {i}) ===")
        print(f"\n完整HTML结构:\n")
        print(str(container))
        print("\n" + "="*100 + "\n")
        break
