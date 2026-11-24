import tempfile
import unittest
from pathlib import Path

from exchange import IntegrationError, load
from processor import process


class TestProcessor(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)
        self.result_file = self.folder / "result.json"

    def tearDown(self):
        self.temp_dir.cleanup()

    def make_source(self, text):
        return {
            "version": 1,
            "type": "source",
            "text": text,
            "source_name": "input.txt"
        }

    def test_replace_one_occurrence(self):
        source = self.make_source("кот и собака")

        result = process(
            source, self.result_file, "кот", "пёс"
        )

        self.assertEqual(result["text"], "пёс и собака")
        self.assertEqual(result["replacements"], 1)
        self.assertEqual(result["positions"], [0])

    def test_replace_multiple_occurrences(self):
        source = self.make_source("кот, кот и ещё кот")

        result = process(
            source, self.result_file, "кот", "пёс"
        )

        self.assertEqual(result["text"], "пёс, пёс и ещё пёс")
        self.assertEqual(result["replacements"], 3)
        self.assertEqual(result["positions"], [0, 5, 15])

    def test_no_occurrences(self):
        source = self.make_source("Собака и попугай")

        result = process(
            source, self.result_file, "кот", "пёс"
        )

        self.assertEqual(result["text"], "Собака и попугай")
        self.assertEqual(result["replacements"], 0)
        self.assertEqual(result["positions"], [])

    def test_empty_replacement(self):
        source = self.make_source("кот и собака")

        result = process(
            source, self.result_file, "кот ", ""
        )

        self.assertEqual(result["text"], "и собака")
        self.assertEqual(result["replacements"], 1)

    def test_empty_search_string(self):
        source = self.make_source("Любой текст")

        with self.assertRaises(ValueError):
            process(source, self.result_file, "", "замена")

    def test_non_string_search_value(self):
        source = self.make_source("Любой текст")

        with self.assertRaises(ValueError):
            process(source, self.result_file, 123, "замена")

    def test_non_string_replacement(self):
        source = self.make_source("Любой текст")

        with self.assertRaises(ValueError):
            process(source, self.result_file, "текст", 123)

    def test_invalid_source_message(self):
        with self.assertRaises(IntegrationError):
            process(
                "не словарь",
                self.result_file,
                "кот",
                "пёс"
            )

    def test_wrong_source_version(self):
        source = self.make_source("кот")
        source["version"] = 2

        with self.assertRaises(IntegrationError):
            process(source, self.result_file, "кот", "пёс")

    def test_wrong_source_type(self):
        source = self.make_source("кот")
        source["type"] = "result"

        with self.assertRaises(IntegrationError):
            process(source, self.result_file, "кот", "пёс")

    def test_non_string_source_text(self):
        source = self.make_source("кот")
        source["text"] = 123

        with self.assertRaises(IntegrationError):
            process(source, self.result_file, "кот", "пёс")

    def test_result_is_saved_to_json(self):
        source = self.make_source("кот и кот")

        process(source, self.result_file, "кот", "пёс")

        self.assertTrue(self.result_file.exists())

        saved_result = load(self.result_file, "result")

        self.assertEqual(saved_result["text"], "пёс и пёс")
        self.assertEqual(saved_result["replacements"], 2)
        self.assertEqual(saved_result["positions"], [0, 6])


if __name__ == "__main__":
    unittest.main()
