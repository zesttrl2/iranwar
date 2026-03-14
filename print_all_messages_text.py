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
    msg_id = container.get('data-post')
    if msg_id:
        msg_id = int(msg_id.split('/')[-1])
    
    time_element = container.find('time', class_='time')
    msg_date = None
    if time_element and time_element.get('datetime'):
        from datetime import datetime
        dt = datetime.fromisoformat(time_element['datetime'].replace('Z', '+00:00'))
        dt_local = dt.astimezone()
        msg_date = dt_local.strftime('%Y-%m-%d %H:%M:%S')
    
    text_element = container.find('div', class_='tgme_widget_message_text')
    text = text_element.get_text(separator='\n', strip=True) if text_element else '无文本'
    
    print(f"--- 消息 {i+1} (ID: {msg_id}, 时间: {msg_date}) ---")
    print(f"\n文本内容:\n{text}")
    print("\n" + "-"*80 + "\n")
