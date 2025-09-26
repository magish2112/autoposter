from backend.observers import wordpress_poster

def publish_test_post():
    title = "Тестовый пост"
    content = "<p>Это тестовый пост, опубликованный для проверки работы автопостинга.</p>"
    try:
        # Если в вашем модуле функция называется post_to_wordpress:
        response = wordpress_poster.post_to_wordpress(title=title, content=content, source_url="http://example.com")
        print("Пост успешно опубликован. Ответ сервера:")
        print(response.json())
    except Exception as e:
        print("Ошибка при публикации тестового поста:", e)

if __name__ == "__main__":
    publish_test_post() 