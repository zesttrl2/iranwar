from flask import Flask, render_template, send_from_directory
from database import get_all_messages, get_message_by_id, deserialize_media_list
from config import Config
import os

app = Flask(__name__)

@app.context_processor
def inject_config():
    return dict(config=Config)

@app.route('/')
def index():
    print("=== 访问首页 ===")
    messages = get_all_messages()
    processed_messages = []
    for msg in messages:
        msg_dict = dict(msg)
        msg_dict['media_list'] = deserialize_media_list(msg_dict.get('media_list'))
        processed_messages.append(msg_dict)
    print(f"共处理 {len(processed_messages)} 条消息")
    return render_template('index.html', messages=processed_messages)

@app.route('/test')
def test_page():
    return "Flask服务器正常运行！"

@app.route('/message/<int:msg_id>')
def message_detail(msg_id):
    print(f"=== 访问消息详情: ID={msg_id} ===")
    msg = get_message_by_id(msg_id)
    if msg:
        msg_dict = dict(msg)
        msg_dict['media_list'] = deserialize_media_list(msg_dict.get('media_list'))
        print(f"找到消息: {msg_dict['translated_text'][:30]}...")
        return render_template('message.html', message=msg_dict)
    print("未找到消息")
    return render_template('message.html', message=None)

@app.route('/media/<filename>')
def media(filename):
    return send_from_directory(Config.MEDIA_PATH, filename)

if __name__ == '__main__':
    print("="*50)
    print("测试Flask服务器")
    print("="*50)
    print("测试主页: http://localhost:5000/")
    print("测试路由: http://localhost:5000/test")
    print("测试消息: http://localhost:5000/message/153")
    print("="*50)
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
