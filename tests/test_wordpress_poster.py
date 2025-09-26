from backend.observers import wordpress_poster

# Определяем фиктивный объект ответа
class FakeResponse:
    def __init__(self, json_data, status_code):
        self.json_data = json_data
        self.status_code = status_code
    def json(self):
        return self.json_data

def fake_post(url, json, auth, timeout):
    return FakeResponse({"message": "Success"}, 200)

def test_post_to_wordpress_success(monkeypatch):
    monkeypatch.setattr("backend.observers.wordpress_poster.requests.post", fake_post)
    # Обращаемся к функции post_to_wordpress вместо несуществующей post
    response = wordpress_poster.post_to_wordpress(title="Test WP Post", content="Test content", source_url="http://example.com")
    assert response.status_code == 200, "Ожидается статус 200 при успешном постинге"

def test_post_to_wordpress_failure(monkeypatch):
    def fake_post_fail(url, json, auth, timeout):
        resp = FakeResponse({}, 400)
        def raise_err():
            raise Exception("HTTP Error")
        resp.raise_for_status = raise_err
        return resp

    monkeypatch.setattr("backend.observers.wordpress_poster.requests.post", fake_post_fail)
    try:
        wordpress_poster.post_to_wordpress(title="Fail Post", content="Fail content", source_url="http://example.com")
    except Exception as e:
        assert "HTTP Error" in str(e), "Ожидается ошибка HTTP Error при неудачном постинге" 