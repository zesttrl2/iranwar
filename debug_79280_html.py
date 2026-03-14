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
    
    if msg_id == 79280:
        print(f"=== 找到消息79280 ===")
        print(f"\n完整HTML结构:\n")
        print(str(container))
        print(f"\n{'='*100}\n")
        
        print(f"\n=== 查找所有文本元素 ===")
        text_elements = container.find_all('div', class_='tgme_widget_message_text')
        print(f"\n找到 {len(text_elements)} 个文本元素\n")
        
        for j, elem in enumerate(text_elements):
            print(f"--- 文本元素 {j+1} ---\n")
            print(elem.get_text(separator='\n', strip=True))
            print(f"\nHTML:\n{str(elem)}")
            print("\n" + "-"*80 + "\n")
        break
