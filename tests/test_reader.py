import tempfile
import unittest
from pathlib import Path

from exchange import load
from reader import read_source


class TestReader(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_read_source_success(self):
        source = self.folder / "input.txt"
        exchange_file = self.folder / "exchange" / "source.json"

        source.write_text("Привет, мир!", encoding="utf-8")

        result = read_source(source, exchange_file)

        self.assertEqual(result["text"], "Привет, мир!")
        self.assertEqual(result["type"], "source")
        self.assertEqual(result["version"], 1)
        self.assertEqual(result["source_name"], "input.txt")

    def test_read_source_creates_json_file(self):
        source = self.folder / "input.txt"
        exchange_file = self.folder / "exchange" / "source.json"

        source.write_text("Тестовый текст", encoding="utf-8")

        read_source(source, exchange_file)

        self.assertTrue(exchange_file.exists())

        saved_data = load(exchange_file, "source")
        self.assertEqual(saved_data["text"], "Тестовый текст")

    def test_read_empty_file(self):
        source = self.folder / "empty.txt"
        exchange_file = self.folder / "source.json"

        source.write_text("", encoding="utf-8")

        result = read_source(source, exchange_file)

        self.assertEqual(result["text"], "")

    def test_read_source_with_cyrillic(self):
        source = self.folder / "russian.txt"
        exchange_file = self.folder / "source.json"

        source.write_text(
            "Кириллица: ёжик, яблоко, Москва",
            encoding="utf-8"
        )

        result = read_source(source, exchange_file)

        self.assertEqual(
            result["text"],
            "Кириллица: ёжик, яблоко, Москва"
        )

    def test_read_missing_file(self):
        source = self.folder / "missing.txt"
        exchange_file = self.folder / "source.json"

        with self.assertRaises(ValueError):
            read_source(source, exchange_file)

    def test_read_invalid_encoding(self):
        source = self.folder / "invalid.txt"
        exchange_file = self.folder / "source.json"

        source.write_bytes(b"\xff\xfe\xfa")

        with self.assertRaises(ValueError):
            read_source(source, exchange_file)


if __name__ == "__main__":
    unittest.main()
