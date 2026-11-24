import json
import tempfile
import unittest
from pathlib import Path

from main import run


class TestIntegration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

        self.source = self.folder / "input.txt"
        self.output = self.folder / "output.txt"
        self.workdir = self.folder / "exchange"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_full_file_processing_cycle(self):
        original_text = "кот, собака, кот"
        self.source.write_text(original_text, encoding="utf-8")

        result = run(
            self.source,
            self.output,
            "кот",
            "пёс",
            self.workdir
        )

        expected_text = "пёс, собака, пёс"

        self.assertEqual(
            self.output.read_text(encoding="utf-8"),
            expected_text
        )
        self.assertEqual(result["replacements"], 2)
        self.assertEqual(result["positions"], [0, 13])

    def test_exchange_files_have_correct_structure(self):
        self.source.write_text("кот и кот", encoding="utf-8")

        run(
            self.source,
            self.output,
            "кот",
            "пёс",
            self.workdir
        )

        source_json = self.workdir / "source.json"
        result_json = self.workdir / "result.json"

        self.assertTrue(source_json.exists())
        self.assertTrue(result_json.exists())

        source_data = json.loads(
            source_json.read_text(encoding="utf-8")
        )
        result_data = json.loads(
            result_json.read_text(encoding="utf-8")
        )

        self.assertEqual(source_data["type"], "source")
        self.assertEqual(source_data["version"], 1)
        self.assertEqual(source_data["text"], "кот и кот")

        self.assertEqual(result_data["type"], "result")
        self.assertEqual(result_data["version"], 1)
        self.assertEqual(result_data["text"], "пёс и пёс")
        self.assertEqual(result_data["replacements"], 2)

    def test_unicode_text_processing(self):
        self.source.write_text(
            "Ёжик живёт в Москве. Ёжик любит яблоки.",
            encoding="utf-8"
        )

        run(
            self.source,
            self.output,
            "Ёжик",
            "Зайчик",
            self.workdir
        )

        self.assertEqual(
            self.output.read_text(encoding="utf-8"),
            "Зайчик живёт в Москве. Зайчик любит яблоки."
        )

    def test_replacement_with_empty_string(self):
        self.source.write_text(
            "Удалить кот и кот",
            encoding="utf-8"
        )

        result = run(
            self.source,
            self.output,
            "кот",
            "",
            self.workdir
        )

        self.assertEqual(
            self.output.read_text(encoding="utf-8"),
            "Удалить  и "
        )
        self.assertEqual(result["replacements"], 2)

    def test_empty_source_file(self):
        self.source.write_text("", encoding="utf-8")

        result = run(
            self.source,
            self.output,
            "кот",
            "пёс",
            self.workdir
        )

        self.assertEqual(
            self.output.read_text(encoding="utf-8"),
            ""
        )
        self.assertEqual(result["replacements"], 0)

    def test_missing_source_does_not_create_output(self):
        missing_source = self.folder / "missing.txt"

        with self.assertRaises(ValueError):
            run(
                missing_source,
                self.output,
                "кот",
                "пёс",
                self.workdir
            )

        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
