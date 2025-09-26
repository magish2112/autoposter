import pytest
from backend.subject import Subject

def test_attach_notify_detach():
    subject = Subject()
    results = []

    def observer(data):
        results.append(data)
    
    # Прикрепляем наблюдателя и вызываем notify
    subject.attach(observer)
    subject.notify("Test")
    assert results == ["Test"]

    # Отсоединяем наблюдателя и проверяем, что уведомлений больше нет
    subject.detach(observer)
    results.clear()
    subject.notify("Test2")
    assert results == [] 