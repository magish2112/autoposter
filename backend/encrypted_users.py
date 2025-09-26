import os
import json
from cryptography.fernet import Fernet

# Получение ключа шифрования из переменных окружения.
# Рекомендуется сгенерировать ключ через Fernet.generate_key() и сохранить его в переменную окружения ENCRYPTION_KEY.
ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY")
if not ENCRYPTION_KEY:
    raise Exception("Переменная окружения ENCRYPTION_KEY не установлена.")

# Преобразуем ключ в байты, если он передан как строка.
if isinstance(ENCRYPTION_KEY, str):
    key_bytes = ENCRYPTION_KEY.encode('utf-8')
else:
    key_bytes = ENCRYPTION_KEY

# Инициализируем объект Fernet с ключом.
cipher = Fernet(key_bytes)

# Определяем путь к файлу, где хранятся зашифрованные данные пользователей.
USER_DATA_FILE = os.path.join(os.path.dirname(__file__), "users.enc")

def load_user_data():
    """
    Дешифрует и возвращает данные пользователей из файла в виде словаря.
    Если файла нет, возвращает пустой словарь.
    """
    if not os.path.exists(USER_DATA_FILE):
        return {}
    with open(USER_DATA_FILE, "rb") as f:
        encrypted_data = f.read()
    try:
        decrypted_data = cipher.decrypt(encrypted_data)
        return json.loads(decrypted_data.decode("utf-8"))
    except Exception as e:
        print("Ошибка при дешифровке данных пользователей:", e)
        return {}

def save_user_data(data):
    """
    Сохраняет данные о пользователях (например, в виде словаря) в зашифрованном виде в файл.
    """
    try:
        json_data = json.dumps(data).encode("utf-8")
        encrypted_data = cipher.encrypt(json_data)
        with open(USER_DATA_FILE, "wb") as f:
            f.write(encrypted_data)
    except Exception as e:
        print("Ошибка при сохранении данных о пользователях:", e) 