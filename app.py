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
    messages = get_all_messages()
    processed_messages = []
    for msg in messages:
        msg_dict = dict(msg)
        msg_dict['media_list'] = deserialize_media_list(msg_dict.get('media_list'))
        processed_messages.append(msg_dict)
    return render_template('index.html', messages=processed_messages)

@app.route('/message/<int:msg_id>')
def message_detail(msg_id):
    msg = get_message_by_id(msg_id)
    if msg:
        msg_dict = dict(msg)
        msg_dict['media_list'] = deserialize_media_list(msg_dict.get('media_list'))
        return render_template('message.html', message=msg_dict)
    return render_template('message.html', message=None)

@app.route('/media/<filename>')
def media(filename):
    return send_from_directory(Config.MEDIA_PATH, filename)

def run_flask():
    app.run(host=Config.FLASK_HOST, port=Config.FLASK_PORT, debug=Config.FLASK_DEBUG, use_reloader=False)

if __name__ == '__main__':
    print(f"启动Flask服务器: http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    run_flask()
