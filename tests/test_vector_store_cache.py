import tempfile
import unittest
from unittest.mock import patch

from src.ai_error_fixer.store import LocalVectorDB


class VectorStoreCacheTests(unittest.TestCase):
    def test_load_store_reuses_cached_instances_for_same_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch("src.ai_error_fixer.store.HuggingFaceEmbeddings", return_value=object()):
                vector_db = LocalVectorDB(temp_dir)

                sentinel = object()
                vector_db._store_cache[vector_db.cache_key] = sentinel
                reloaded_store = vector_db.load_store()

                self.assertIs(reloaded_store, sentinel)


if __name__ == "__main__":
    unittest.main()
