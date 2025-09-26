import json
import os
from datetime import datetime, timedelta
from backend.observers import validator

def setup_publications_file(tmp_path, monkeypatch):
    # Создаем временный файл publications.json и подменяем путь в модуле validator
    pub_file = tmp_path / "publications.json"
    monkeypatch.setattr(validator, "PUBLICATIONS_FILE", str(pub_file))
    if pub_file.exists():
        pub_file.unlink()
    return pub_file

def test_load_when_file_not_exist(tmp_path, monkeypatch):
    setup_publications_file(tmp_path, monkeypatch)
    publications = validator.load_publications()
    assert publications == []

def test_save_and_load_publication(tmp_path, monkeypatch):
    pub_file = setup_publications_file(tmp_path, monkeypatch)
    current_date = datetime.now().isoformat()
    news_item = {"title": "Test Title", "published": current_date}
    validator.save_publication(news_item)
    
    loaded = validator.load_publications()
    assert len(loaded) == 1
    assert loaded[0]["title"] == "Test Title"

def test_validate_publication(tmp_path, monkeypatch):
    setup_publications_file(tmp_path, monkeypatch)
    current_date = datetime.now().isoformat()
    # Первая публикация должна пройти валидацию
    news_item1 = {"title": "Unique News", "published": current_date}
    valid1 = validator.validate_publication(news_item1)
    assert valid1 is True
    
    # Сохраняем новость и затем проверяем дубликат
    validator.save_publication(news_item1)
    news_item2 = {"title": "Unique News", "published": current_date}
    valid2 = validator.validate_publication(news_item2)
    assert valid2 is False

def test_validate_publication_old(tmp_path, monkeypatch):
    setup_publications_file(tmp_path, monkeypatch)
    # Создаем публикацию старше 30 дней
    old_date = (datetime.now() - timedelta(days=31)).strftime('%a, %d %b %Y %H:%M:%S GMT')
    pub = {"title": "Old News", "published": old_date, "wordpress_id": 2}
    validator.save_publication(pub)

    # При совпадении заголовка, публикация должна быть допустимой, если старая
    current_date = datetime.now().strftime('%a, %d %b %Y %H:%M:%S GMT')
    news_item = {"title": "Old News", "published": current_date}
    valid = validator.validate_publication(news_item)
    assert valid is True 