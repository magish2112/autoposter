from flask import Blueprint, request, jsonify
import jwt
import datetime
from werkzeug.security import check_password_hash, generate_password_hash
import json
import os

from backend.config import SECRET_KEY

# Blueprint для авторизации
auth_bp = Blueprint('auth', __name__)

# Файл для хранения пользователей
USERS_FILE = os.path.join(os.path.dirname(__file__), "..", "users.json")

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

@auth_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or "email" not in data or "password" not in data:
        return jsonify({"error": "Неверный формат данных"}), 400
    email = data["email"]
    password = data["password"]
    users = load_users()
    if email in users:
        return jsonify({"error": "Пользователь с таким email уже существует"}), 400
    hashed = generate_password_hash(password)
    users[email] = {"password": hashed}
    save_users(users)
    return jsonify({"status": "user registered"}), 201

@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data or "email" not in data or "password" not in data:
        return jsonify({"error": "Неверный формат данных"}), 400
    email = data["email"]
    password = data["password"]
    users = load_users()
    user = users.get(email)
    if user and check_password_hash(user["password"], password):
        token = jwt.encode({
            "email": email,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }, SECRET_KEY, algorithm="HS256")
        return jsonify({"token": token})
    return jsonify({"error": "Неверные учетные данные"}), 401

@auth_bp.route("/api/user_exists", methods=["GET"])
def user_exists():
    email = request.args.get("email")
    if not email:
        return jsonify({"error": "Email не указан"}), 400
    users = load_users()
    exists = email in users
    return jsonify({"exists": exists}) 