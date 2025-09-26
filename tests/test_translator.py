import unittest
from backend.observers.translator import translate_text

class TestTranslator(unittest.TestCase):
    def test_translation(self):
        result = translate_text("Hello")
        self.assertEqual(result, "Привет")  # Замените на ожидаемый результат

if __name__ == '__main__':
    unittest.main()