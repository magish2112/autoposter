class Subject:
    def __init__(self):
        self.observers = []

    def add_observer(self, observer):
        """Добавляет наблюдателя в список."""
        self.observers.append(observer)

    def remove_observer(self, observer):
        """Удаляет наблюдателя из списка, если он там присутствует."""
        if observer in self.observers:
            self.observers.remove(observer)

    def notify_observers(self, message):
        """Оповещает всех наблюдателей переданным сообщением."""
        for observer in self.observers:
            observer.update(message) 