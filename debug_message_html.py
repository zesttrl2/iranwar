import requests
from bs4 import BeautifulSoup
from config import Config

channel_url = f"https://t.me/s/{Config.TELEGRAM_CHANNEL_USERNAME.lstrip('@')}"

print(f"[INFO] 正在访问频道: {channel_url}")
response = requests.get(channel_url, timeout=10)
print(f"[INFO] 网页状态码: {response.status_code}")

soup = BeautifulSoup(response.text, 'html.parser')

message_containers = soup.find_all('div', class_='tgme_widget_message')

print(f"\n=== 消息容器数量: {len(message_containers)} ===\n")

for i, container in enumerate(message_containers):
    print(f"--- 消息 {i+1} ---")
    
    # 打印完整的HTML结构（前1000字符）
    html = str(container)
    print(f"\nHTML结构（前2000字符）:")
    print(html[:2000])
    
    print("\n" + "="*80 + "\n")
    
    # 只看前3个消息
    if i >= 2:
        break
