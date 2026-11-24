import json
import tempfile
import unittest
from pathlib import Path

from writer import write_result


class TestWriter(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_result_file(self, data, name="result.json"):
        path = self.folder / name
        path.write_text(
            json.dumps(data, ensure_ascii=False),
            encoding="utf-8"
        )
        return path

    def test_write_result_success(self):
        result_file = self.create_result_file({
            "version": 1,
            "type": "result",
            "text": "Новый текст",
            "source_name": "input.txt",
            "replacements": 1,
            "positions": [0]
        })

        output = self.folder / "output.txt"

        returned_path = write_result(result_file, output)

        self.assertTrue(output.exists())
        self.assertEqual(
            output.read_text(encoding="utf-8"),
            "Новый текст"
        )
        self.assertEqual(returned_path, output)

    def test_write_result_creates_parent_directory(self):
        result_file = self.create_result_file({
            "version": 1,
            "type": "result",
            "text": "Текст",
            "source_name": "input.txt",
            "replacements": 0,
            "positions": []
        })

        output = self.folder / "nested" / "folder" / "output.txt"

        write_result(result_file, output)

        self.assertTrue(output.exists())
        self.assertEqual(
            output.read_text(encoding="utf-8"),
            "Текст"
        )

    def test_write_empty_result(self):
        result_file = self.create_result_file({
            "version": 1,
            "type": "result",
            "text": "",
            "source_name": "input.txt",
            "replacements": 0,
            "positions": []
        })

        output = self.folder / "empty.txt"

        write_result(result_file, output)

        self.assertTrue(output.exists())
        self.assertEqual(
            output.read_text(encoding="utf-8"),
            ""
        )

    def test_write_result_with_cyrillic(self):
        text = "Проверка кириллицы: ёжик, Москва"

        result_file = self.create_result_file({
            "version": 1,
            "type": "result",
            "text": text,
            "source_name": "input.txt",
            "replacements": 0,
            "positions": []
        })

        output = self.folder / "russian.txt"

        write_result(result_file, output)

        self.assertEqual(
            output.read_text(encoding="utf-8"),
            text
        )

    def test_write_result_missing_json(self):
        missing_file = self.folder / "missing.json"
        output = self.folder / "output.txt"

        with self.assertRaises(ValueError):
            write_result(missing_file, output)

    def test_write_result_wrong_type(self):
        result_file = self.create_result_file({
            "version": 1,
            "type": "source",
            "text": "Текст"
        })

        output = self.folder / "output.txt"

        with self.assertRaises(ValueError):
            write_result(result_file, output)

    def test_write_result_wrong_version(self):
        result_file = self.create_result_file({
            "version": 2,
            "type": "result",
            "text": "Текст"
        })

        output = self.folder / "output.txt"

        with self.assertRaises(ValueError):
            write_result(result_file, output)


if __name__ == "__main__":
    unittest.main()
