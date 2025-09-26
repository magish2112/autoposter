import pytest
import feedparser
from backend.observers import data_collector

# Фейковый ответ для имитации requests.get
class FakeResponse:
    def __init__(self, content, status_code=200):
        self.content = content
        self.status_code = status_code
        self.text = content.decode('utf-8') if isinstance(content, bytes) else content

    def raise_for_status(self):
        if self.status_code != 200:
            raise Exception("HTTP Error")

def fake_get_rss(url, timeout=10):
    return FakeResponse(
        b"""<?xml version="1.0" encoding="UTF-8"?>
                <rss version="2.0">
                  <channel>
                    <title>Fake RSS Feed</title>
                    <item><title>Entry 1</title><link>http://fake-rss.com/news1</link></item>
                  </channel>
                </rss>""",
        200
    )

def fake_get_full(url, timeout):
    fake_html = b"<html><body><div>Full content of the news.</div></body></html>"
    return FakeResponse(fake_html, 200)

def test_fetch_rss_feed(monkeypatch):
    monkeypatch.setattr("backend.observers.data_collector.requests.get", fake_get_rss)
    feed = data_collector.fetch_rss_feed("http://fake-url.com/rss")
    assert feed is not None, "Feed должен быть не None"
    assert hasattr(feed, "entries"), "Feed должен иметь атрибут 'entries'"
    assert len(feed.entries) > 0, "Feed entries должен содержать хотя бы 1 элемент"

def test_fetch_full_content(monkeypatch):
    monkeypatch.setattr("backend.observers.data_collector.requests.get", fake_get_full)
    html = data_collector.fetch_full_content("http://example.com/news1")
    assert "Full content of the news" in html

def test_collect_news(monkeypatch, tmp_path):
    # Устанавливаем фиктивные функции для работы с базой данных обработанных URL
    monkeypatch.setattr("backend.processed_news_db.is_url_processed", lambda url: False)
    monkeypatch.setattr("backend.processed_news_db.mark_url_as_processed", lambda url: None)

    # Создаем временный файл для источников
    sources_file = tmp_path / "sources.txt"
    sources_file.write_text("http://fake-rss.com/rss\n")
    
    monkeypatch.setattr("backend.observers.data_collector.requests.get", fake_get_rss)
    # Подменяем получение полного контента
    monkeypatch.setattr("backend.observers.data_collector.fetch_full_content", lambda url, timeout=10: "Full news content")
    
    news_list = data_collector.collect_news(str(sources_file))
    assert len(news_list) > 0, "Список новостей должен быть непустым"
    first_news = news_list[0]
    assert "title" in first_news
    assert "full_content" in first_news 

# Новый тест для проверки обработки дубликатов URL

def test_collect_news_duplicates(monkeypatch, tmp_path):
    processed = set()
    
    def fake_is_url_processed(url):
        return url in processed
    
    def fake_mark_url_as_processed(url):
        processed.add(url)
    
    monkeypatch.setattr("backend.processed_news_db.is_url_processed", fake_is_url_processed)
    monkeypatch.setattr("backend.processed_news_db.mark_url_as_processed", fake_mark_url_as_processed)
    
    # Фейковая RSS-лента с двумя записями, имеющими одинаковый URL
    def fake_get_rss_dup(url, timeout=10):
        return FakeResponse(
            b"""<?xml version='1.0' encoding='UTF-8'?>\n<rss version='2.0'>\n  <channel>\n    <title>Fake RSS Feed</title>\n    <item><title>Entry 1</title><link>http://fake-rss.com/news1</link></item>\n    <item><title>Entry 1 Duplicate</title><link>http://fake-rss.com/news1</link></item>\n  </channel>\n</rss>""",
            200
        )
    monkeypatch.setattr("backend.observers.data_collector.requests.get", fake_get_rss_dup)
    monkeypatch.setattr("backend.observers.data_collector.fetch_full_content", lambda url, timeout=10: "Full news content")
    
    sources_file = tmp_path / "sources.txt"
    sources_file.write_text("http://fake-rss.com/rss\n")
    
    from backend.observers import data_collector
    news_list = data_collector.collect_news(str(sources_file))
    
    # Ожидается, что при наличии дубликатов будет обработана только одна новость
    assert len(news_list) == 1, "Дубликаты не должны обрабатываться более одного раза" 