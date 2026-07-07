import tempfile
import unittest
from pathlib import Path

from src.ai_error_fixer.code_loader import load_log_content, load_source_files


class CodeLoaderTests(unittest.TestCase):
    def test_load_source_files_recursively_from_project_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "app").mkdir()
            (root / "app" / "main.py").write_text("print('hello')\n", encoding="utf-8")
            (root / "app" / "utils").mkdir()
            (root / "app" / "utils" / "helper.js").write_text("console.log('hi')\n", encoding="utf-8")
            (root / "app" / "README.md").write_text("# sample\n", encoding="utf-8")
            (root / ".venv").mkdir()
            (root / ".venv" / "ignored.py").write_text("secret\n", encoding="utf-8")

            source_files = load_source_files(root)
            paths = [item["path"] for item in source_files]

            self.assertEqual(len(source_files), 3)
            self.assertTrue(any("main.py" in path for path in paths))
            self.assertTrue(any("helper.js" in path for path in paths))
            self.assertTrue(any("README.md" in path for path in paths))
            self.assertFalse(any("ignored.py" in path for path in paths))

    def test_load_log_content_reads_file_when_logs_value_is_a_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            log_path = Path(temp_dir) / "app.log"
            log_path.write_text("Traceback (most recent call last):\nValueError\n", encoding="utf-8")

            self.assertEqual(load_log_content(str(log_path)), log_path.read_text(encoding="utf-8"))

    def test_load_log_content_returns_raw_text_when_value_is_not_a_file_path(self):
        log_text = "Traceback (most recent call last):\nRuntimeError"

        self.assertEqual(load_log_content(log_text), log_text)


if __name__ == "__main__":
    unittest.main()
