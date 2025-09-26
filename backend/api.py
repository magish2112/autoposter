from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
from backend.main import start_autoposter, stop_autoposter, get_status
from backend.auth import auth_bp
from backend.config import RSS_SOURCES_FILE

app = Flask(__name__)
CORS(app)

# Регистрируем blueprint для авторизации
app.register_blueprint(auth_bp)

# Функция для сохранения источников в текстовом формате
def save_sources(sources):
    print("Сохранение источников в файл:", RSS_SOURCES_FILE)
    print("Список для сохранения:", sources)
    with open(RSS_SOURCES_FILE, "w", encoding="utf-8") as f:
        for source in sources:
            f.write(source + "\n")
    # Дополнительная проверка после записи
    saved_sources = get_sources()
    print("Содержимое файла после сохранения:", saved_sources)

# Функция для чтения источников из текстового файла
def get_sources():
    try:
        if not os.path.exists(RSS_SOURCES_FILE):
            default_sources = [
                "https://techcrunch.com/feed/",
                "https://www.theverge.com/rss/index.xml",
                "https://www.wired.com/category/science/feed/"
            ]
            save_sources(default_sources)
            return default_sources
        with open(RSS_SOURCES_FILE, "r", encoding="utf-8") as f:
            sources = [line.strip() for line in f if line.strip()]
        return sources
    except Exception as e:
        print("Ошибка чтения источников:", e)
        return []

@app.route("/")
def index():
    frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
    return send_from_directory(frontend_dir, "index.html")

@app.route("/web")
def serve_frontend():
    return send_from_directory("../frontend", "index.html")

@app.route("/api/run", methods=["POST"])
def run():
    try:
        start_autoposter()
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/stop", methods=["POST"])
def stop():
    try:
        stop_autoposter()
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/status", methods=["GET"])
def status():
    try:
        status_data = get_status()
        return jsonify(status_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/sources", methods=["GET", "POST"])
def manage_sources():
    if request.method == "GET":
        try:
            sources = get_sources()
            print("GET /api/sources, sources:", sources)
            return jsonify({"sources": sources, "count": len(sources)})
        except Exception as e:
            return jsonify({"error": "Не удалось загрузить источники", "details": str(e)}), 500
    
    elif request.method == "POST":
        try:
            data = request.get_json()
            print("Полученные данные:", data)
            if not data or "sources" not in data:
                return jsonify({"error": "Отсутствуют данные источников"}), 400
            
            # Поддержка ввода как строки, так и списка:
            if isinstance(data["sources"], list):
                new_sources = [src.strip() for src in data["sources"] if src.strip()]
            elif isinstance(data["sources"], str):
                new_sources = [src.strip() for src in data["sources"].split("\n") if src.strip()]
            else:
                return jsonify({"error": "Неверный формат данных источников"}), 400

            print("Новые источники:", new_sources)
            existing_sources = get_sources()
            print("Существующие источники:", existing_sources)
            updated_sources = list(dict.fromkeys(existing_sources + new_sources))
            print("Обновлённый список источников перед сохранением:", updated_sources)
            
            save_sources(updated_sources)
            
            reloaded_sources = get_sources()
            print("Полученные из файла после обновления:", reloaded_sources)
    
            return jsonify({"message": "Источники успешно обновлены", "count": len(reloaded_sources)})
        except Exception as e:
            return jsonify({"error": "Ошибка при сохранении источников", "details": str(e)}), 500

@app.route("/api/stats", methods=["GET"])
def get_stats():
    try:
        sources_list = get_sources()
        print("Статистика источников:", sources_list)
        sources_count = len(sources_list)
        status_data = get_status()
        published_count = status_data.get("publishedCount", 0)
        try:
            with open("backend/publications.json", "r", encoding="utf-8") as f:
                publications = json.load(f)
                unique_sources = len(set(pub.get("source") for pub in publications))
        except (FileNotFoundError, json.JSONDecodeError):
            unique_sources = 0
        
        return jsonify({
            "sourcesCount": sources_count,
            "publishedCount": published_count,
            "uniqueSourcesUsed": unique_sources
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/<path:filename>')
def serve_frontend_file(filename):
    frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
    return send_from_directory(frontend_dir, filename)

# Проверка прав записи
if os.access(RSS_SOURCES_FILE, os.W_OK):
    print("Есть права на запись в файл:", RSS_SOURCES_FILE)
else:
    print("Нет прав на запись в файл:", RSS_SOURCES_FILE)

if __name__ == "__main__":
    app.run(debug=True) 