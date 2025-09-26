import os
import json

DATA_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "data")
os.makedirs(DATA_DIR, exist_ok=True)
WP_SETTINGS_FILE = os.path.join(DATA_DIR, "wp_settings.json")

DEFAULT_SETTINGS = {
    "categories": [],
    "status": "draft"
}

def get_wp_settings():
    if not os.path.exists(WP_SETTINGS_FILE):
        save_wp_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS
    try:
        with open(WP_SETTINGS_FILE, "r", encoding="utf-8") as f:
            settings = json.load(f)
            return settings
    except Exception:
        return DEFAULT_SETTINGS


def save_wp_settings(settings):
    with open(WP_SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=4) 