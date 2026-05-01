import os
from flask import Flask, render_template, request, jsonify, send_file
import yt_dlp

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

# Эта функция просто проверяет ссылку и достает название (для красоты)
@app.route('/download', methods=['POST'])
def download():
    data = request.json
    url = data.get('url')
    
    if "tiktok.com" in url:
        try:
            ydl_opts = {'quiet': True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                title = info.get('title', 'Видео из TikTok')
                
            return jsonify({"status": "success", "title": title})
        except Exception as e:
            return jsonify({"status": "error", "message": "Не удалось получить видео"})
    else:
        return jsonify({"status": "error", "message": "Неверная ссылка"})

# А ВОТ ЭТО НОВАЯ ФУНКЦИЯ: Она реально скачивает файл!

import time

@app.route('/get_file')
def get_file():
    url = request.args.get('url')
    
    # Создаем уникальное имя, чтобы браузер не путал файлы
    timestamp = int(time.time())
    file_name = f"tiktok_{timestamp}.mp4"
    
    ydl_opts = {
        'format': 'best',
        'outtmpl': file_name,
        'quiet': True
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        # Возвращаем файл и добавляем заголовки, запрещающие кэширование
        response = send_file(file_name, as_attachment=True)
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        
        return response
        
    except Exception as e:
        return f"Произошла ошибка при скачивании: {str(e)}"

if __name__ == '__main__':
    app.run(debug=True)