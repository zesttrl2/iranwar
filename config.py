import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    # 数据库配置
    DATABASE_PATH = os.path.join(BASE_DIR, 'warfront.db')
    
    # 抓取间隔（分钟）
    FETCH_INTERVAL = 3
    
    # 抓取时间窗口（小时）
    FETCH_TIME_WINDOW = 12
    
    # 相似消息时间窗口（小时）
    SIMILAR_WINDOW = 0
    
    # Telegram配置
    TELEGRAM_BOT_TOKEN = '8709541048:AAE6BpMnZ8X-h41SqPEg0KyQDm57_ZaR9-E'
    # 频道列表 - 每个频道包含用户名和显示名称
    TELEGRAM_CHANNELS = [
        {'username': '@wfwitness', 'name': 'WarFront Witness'},
        {'username': '@intelslava', 'name': 'Intel Slava'}
    ]
    
    # 百度翻译配置
    BAIDU_APP_ID = '20260206002553880'
    BAIDU_SECRET_KEY = 'fqPBhtf4t_7Cn1dJqHXA'
    
    # PushPlus配置
    PUSHPLUS_TOKEN = '57575d6a3bfd426983020de6296284a2'
    
    # 服务器域名配置
    SERVER_DOMAIN = 'https://hk1438cp988.vicp.fun'
    
    # 媒体文件保存路径
    MEDIA_PATH = os.path.join(BASE_DIR, 'media')
    
    # Flask配置
    FLASK_HOST = '0.0.0.0'
    FLASK_PORT = 5000
    FLASK_DEBUG = False
    
    # 媒体抓取配置
    FETCH_PHOTOS = True  # 是否抓取图片
    FETCH_VIDEOS = True  # 是否抓取视频
    
    # 媒体显示配置
    SHOW_PHOTOS_IN_PAGE = True  # 页面是否显示图片
    SHOW_VIDEOS_IN_PAGE = True  # 页面是否显示视频
    SHOW_PHOTOS_IN_PUSH = True  # 推送是否显示图片
    SHOW_VIDEOS_IN_PUSH = True  # 推送是否显示视频
    
    # 媒体显示大小
    MEDIA_MAX_WIDTH = 400  # 页面中媒体的最大宽度（像素）
