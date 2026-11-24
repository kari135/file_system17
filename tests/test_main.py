import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import run, main


class TestMain(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)
        self.source = self.folder / "input.txt"
        self.output = self.folder / "output.txt"
        self.workdir = self.folder / "exchange"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_run_success(self):
        self.source.write_text("кот и кот", encoding="utf-8")
        result = run(self.source, self.output, "кот", "пёс", self.workdir)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "пёс и пёс")
        self.assertEqual(result["replacements"], 2)
        self.assertEqual(result["positions"], [0, 6])

    def test_run_without_occurrences(self):
        self.source.write_text("собака и попугай", encoding="utf-8")
        result = run(self.source, self.output, "кот", "пёс", self.workdir)
        self.assertEqual(self.output.read_text(
            encoding="utf-8"), "собака и попугай")
        self.assertEqual(result["replacements"], 0)
        self.assertEqual(result["positions"], [])

    def test_run_empty_replacement(self):
        self.source.write_text("кот и собака", encoding="utf-8")
        run(self.source, self.output, "кот ", "", self.workdir)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "и собака")

    def test_run_empty_search_string(self):
        self.source.write_text("Текст", encoding="utf-8")
        with self.assertRaises(ValueError):
            run(self.source, self.output, "", "замена", self.workdir)

    def test_run_same_source_and_output(self):
        self.source.write_text("Текст", encoding="utf-8")
        with self.assertRaises(ValueError):
            run(self.source, self.source, "Текст", "Новый текст", self.workdir)

    def test_run_missing_source(self):
        with self.assertRaises(ValueError):
            run(self.folder / "missing.txt",
                self.output, "кот", "пёс", self.workdir)

    def test_run_creates_work_directory(self):
        self.source.write_text("кот", encoding="utf-8")
        run(self.source, self.output, "кот", "пёс", self.workdir)
        self.assertTrue(self.workdir.exists())
        self.assertTrue((self.workdir / "source.json").exists())
        self.assertTrue((self.workdir / "result.json").exists())

    def test_run_preserves_cyrillic(self):
        self.source.write_text("Москва — красивый город", encoding="utf-8")
        run(self.source, self.output, "Москва", "Казань", self.workdir)
        self.assertEqual(self.output.read_text(
            encoding="utf-8"), "Казань — красивый город")

    def test_main_success(self):
        with patch(
            "sys.argv",
            ["main.py", "input.txt", "output.txt", "кот", "пёс"]
        ):
            with patch("main.run") as mock_run:
                mock_run.return_value = {
                    "replacements": 2, "positions": [0, 6]}
                with patch("builtins.print") as mock_print:
                    main()
        mock_run.assert_called_once()
        self.assertEqual(mock_print.call_count, 4)

    def test_main_handles_error(self):
        with patch(
            "sys.argv",
            ["main.py", "input.txt", "output.txt", "кот", "пёс"]
        ):
            with patch("main.run", side_effect=ValueError("Ошибка теста")):
                with self.assertRaises(SystemExit) as error:
                    main()
        self.assertEqual(error.exception.code, 2)

    def test_main_uses_default_workdir(self):
        with patch(
            "sys.argv",
            ["main.py", "input.txt", "output.txt", "кот", "пёс"]
        ):
            with patch("main.run") as mock_run:
                mock_run.return_value = {"replacements": 0, "positions": []}
                with patch("builtins.print"):
                    main()
        self.assertEqual(mock_run.call_args.args[4], "exchange")


if __name__ == "__main__":
    unittest.main()
