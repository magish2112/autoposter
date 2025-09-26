import io
from backend.main import start_autoposter

def fake_process_news(*args, **kwargs):
    print("Fake processing news")

def test_main(monkeypatch, capsys):
    # Подменяем функцию process_news в окружении start_autoposter
    monkeypatch.setitem(start_autoposter.__globals__, "process_news", fake_process_news)
    start_autoposter()
    captured = capsys.readouterr().out
    assert "Fake processing news" in captured, "Должно быть выведено сообщение о фейковой обработке новостей" 