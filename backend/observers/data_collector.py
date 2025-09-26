import requests
import feedparser
from .logger import log_info, log_error
from bs4 import BeautifulSoup
import asyncio
from pyppeteer import launch
from backend.config import USE_PYPPETEER
from backend.processed_news_db import is_url_processed, mark_url_as_processed

def fetch_rss(url, timeout=10):
    retries = 3
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return feedparser.parse(response.content)
        except Exception as e:
            log_error(f"Попытка {attempt+1} из {retries}: Ошибка при получении RSS с {url}: {e}")
    return None

def fetch_full_content(url, timeout=10):
    if USE_PYPPETEER:
        try:
            return asyncio.get_event_loop().run_until_complete(pyppeteer_fetch(url, timeout))
        except Exception as e:
            log_error(f"Ошибка при использовании Pyppeteer для {url}: {e}")

    retries = 3
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return response.text
        except Exception as e:
            log_error(f"Попытка {attempt+1} из {retries}: Ошибка при получении полного контента с {url}: {e}")
    return ""

async def pyppeteer_fetch(url, timeout):
    browser = await launch(headless=True, args=["--no-sandbox"])
    page = await browser.newPage()
    await page.goto(url, {'timeout': timeout * 1000})
    content = await page.content()
    await browser.close()
    return content

def collect_news(sources_file, timeout=10):
    news_list = []
    try:
        with open(sources_file, "r", encoding="utf-8") as f:
            urls = f.read().splitlines()
        
        for url in urls:
            parsed = fetch_rss(url, timeout)
            if parsed and 'entries' in parsed:
                for entry in parsed.entries:
                    link = entry.get("link", "")
                    if not link:
                        continue
                    if is_url_processed(link):
                        log_info(f"URL уже обработан, пропускаем: {link}")
                        continue
                    news = {
                        "title": entry.get("title", ""),
                        "link": link,
                        "published": entry.get("published", ""),
                        "full_content": fetch_full_content(link, timeout)
                    }
                    news_list.append(news)
                    mark_url_as_processed(link)
            else:
                log_error(f"Не удалось обработать RSS с {url}")
    except Exception as e:
        log_error(f"Ошибка при сборе новостей: {e}")
    return news_list

fetch_rss_feed = fetch_rss

__all__ = ["fetch_rss", "fetch_full_content", "collect_news", "fetch_rss_feed"]

# Минимальное определение класса DataCollector для паттерна Observer

class DataCollector:
    def __init__(self):
        pass

    def update(self, message):
        # Метод, вызываемый субъектом для уведомления наблюдателя
        print("DataCollector получил сообщение:", message)

    def collect_news(self, source):
        # Заглушка: возвращает пустой список новостей для указанного источника.
        # Реализуйте логику сбора новостей по необходимости.
        return [] 