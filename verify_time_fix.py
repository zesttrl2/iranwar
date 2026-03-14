import requests
from bs4 import BeautifulSoup
from config import Config

channel_url = f"https://t.me/s/{Config.TELEGRAM_CHANNEL_USERNAME.lstrip('@')}"

print(f"[INFO] 正在访问频道: {channel_url}")
response = requests.get(channel_url, timeout=10)
print(f"[INFO] 网页状态码: {response.status_code}")

soup = BeautifulSoup(response.text, 'html.parser')

message_containers = soup.find_all('div', class_='tgme_widget_message')
print(f"[INFO] 找到 {len(message_containers)} 个消息容器\n")

for i, container in enumerate(message_containers[:10]):
    print(f"=== 消息 {i+1} ===")
    
    time_element = container.find('time', class_='time')
    if time_element:
        print(f"time标签 (class=time): {time_element}")
        print(f"datetime属性: {time_element.get('datetime')}")
        print(f"time文本内容: {time_element.get_text()}")
    else:
        print("未找到 class=time 的 time 标签")
    
    print()
