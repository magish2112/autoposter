from backend.observers import logger

def test_log_info():
    # Проверка на отсутствие ошибок при логировании
    try:
        logger.log_info("Тестовое информационное сообщение")
    except Exception as e:
        assert False, f"Логирование вызвало исключение: {e}"

def test_log_error():
    try:
        logger.log_error("Тестовое сообщение об ошибке")
    except Exception as e:
        assert False, f"Логирование ошибки вызвало исключение: {e}" 