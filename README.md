# WarFront Witness 消息监控系统

自动抓取Telegram WarFront Witness订阅群消息，翻译并推送通知。

## 功能特性

- 定时抓取Telegram群消息（默认每3分钟）
- 百度翻译自动翻译
- 保存消息图片和视频
- 相似消息检测（前后2小时内）
- PushPlus推送通知
- Flask网页界面展示
- SQLite数据库存储

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置说明

编辑 `config.py` 文件：

### Telegram配置
需要先获取API ID和API Hash：
1. 访问 https://my.telegram.org
2. 登录后进入 API development tools
3. 创建应用获取 API ID 和 API Hash

配置：
```python
TELEGRAM_API_ID = '你的API ID'
TELEGRAM_API_HASH = '你的API Hash'
TELEGRAM_PHONE = '你的手机号（如+8613800138000）'
TELEGRAM_CHAT = 'WarFront Witness'
```

### 其他配置（已预设）
- `FETCH_INTERVAL`: 抓取间隔（分钟）
- `SIMILAR_WINDOW`: 相似消息时间窗口（小时）
- `BAIDU_APP_ID` 和 `BAIDU_SECRET_KEY`: 百度翻译凭证
- `PUSHPLUS_TOKEN`: PushPlus推送Token

## 运行

```bash
python main.py
```

首次运行时需要进行Telegram验证码验证。

## 访问网页

启动后访问：http://localhost:5000

## 项目结构

```
WarFront/
├── config.py              # 配置文件
├── database.py            # 数据库模块
├── telegram_fetcher.py    # Telegram抓取模块
├── translator.py          # 百度翻译模块
├── pushplus.py            # PushPlus推送模块
├── app.py                 # Flask应用
├── main.py                # 主程序入口
├── requirements.txt       # 依赖列表
├── templates/
│   └── index.html        # 网页模板
└── media/                # 媒体文件保存目录（自动创建）
```
