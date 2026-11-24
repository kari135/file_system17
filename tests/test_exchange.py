import json
import tempfile
import unittest
from pathlib import Path

from exchange import IntegrationError, load, save


class TestExchange(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_save_and_load_source(self):
        path = self.folder / "source.json"
        data = {
            "version": 1,
            "type": "source",
            "text": "Привет, мир!",
            "source_name": "input.txt"
        }

        save(path, data)
        result = load(path, "source")

        self.assertEqual(result, data)

    def test_save_and_load_result(self):
        path = self.folder / "result.json"
        data = {
            "version": 1,
            "type": "result",
            "text": "Новый текст",
            "source_name": "input.txt",
            "replacements": 1,
            "positions": [0]
        }

        save(path, data)
        result = load(path, "result")

        self.assertEqual(result, data)

    def test_load_missing_file(self):
        path = self.folder / "missing.json"

        with self.assertRaises(IntegrationError):
            load(path, "source")

    def test_load_invalid_json(self):
        path = self.folder / "invalid.json"
        path.write_text("{invalid json", encoding="utf-8")

        with self.assertRaises(IntegrationError):
            load(path, "source")

    def test_load_wrong_root_type(self):
        path = self.folder / "list.json"
        path.write_text("[]", encoding="utf-8")

        with self.assertRaises(IntegrationError):
            load(path, "source")

    def test_load_wrong_version(self):
        path = self.folder / "version.json"
        data = {
            "version": 2,
            "type": "source",
            "text": "Текст"
        }
        path.write_text(
            json.dumps(data, ensure_ascii=False),
            encoding="utf-8"
        )

        with self.assertRaises(IntegrationError):
            load(path, "source")

    def test_load_wrong_message_type(self):
        path = self.folder / "type.json"
        data = {
            "version": 1,
            "type": "result",
            "text": "Текст"
        }
        path.write_text(
            json.dumps(data, ensure_ascii=False),
            encoding="utf-8"
        )

        with self.assertRaises(IntegrationError):
            load(path, "source")

    def test_load_text_not_string(self):
        path = self.folder / "text.json"
        data = {
            "version": 1,
            "type": "source",
            "text": 123
        }
        path.write_text(
            json.dumps(data),
            encoding="utf-8"
        )

        with self.assertRaises(IntegrationError):
            load(path, "source")


if __name__ == "__main__":
    unittest.main()
