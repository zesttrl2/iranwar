import requests
from bs4 import BeautifulSoup

url = "https://t.me/wfwitness/79239"
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

session = requests.Session()
response = session.get(url, timeout=10, headers=headers)

with open('photo_page.html', 'w', encoding='utf-8') as f:
    f.write(response.text)

print("页面已保存到 photo_page.html")

soup = BeautifulSoup(response.text, 'html.parser')
print("\n查找所有img标签...")
imgs = soup.find_all('img')
for i, img in enumerate(imgs):
    print(f"\nImg {i+1}:")
    print(f"  src: {img.get('src')}")
    print(f"  class: {img.get('class')}")

print("\n查找所有带类的元素...")
elements = soup.find_all(class_=True)
for elem in elements[:20]:
    print(f"{elem.name} - class: {elem.get('class')}")
