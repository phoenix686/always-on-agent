import tempfile
import unittest
from pathlib import Path

import storage


class StorageSafetyTests(unittest.TestCase):
    def test_sql_like_text_is_stored_as_data(self):
        original_path = storage.DATABASE_PATH

        with tempfile.TemporaryDirectory() as directory:
            storage.DATABASE_PATH = Path(directory) / "test.db"
            malicious_text = "'); DROP TABLE memories; --"

            storage.add_memory(malicious_text)
            storage.add_memory("second memory")

            memories = storage.get_memories()
            contents = [memory["content"] for memory in memories]

            self.assertIn(malicious_text, contents)
            self.assertIn("second memory", contents)

        storage.DATABASE_PATH = original_path

    def test_delete_reminder_uses_id(self):
        original_path = storage.DATABASE_PATH

        with tempfile.TemporaryDirectory() as directory:
            storage.DATABASE_PATH = Path(directory) / "test.db"
            storage.add_reminder("test", "2026-11-29", "11:00")
            reminder_id = storage.get_reminders()[0]["id"]

            self.assertTrue(storage.delete_reminder(reminder_id))
            self.assertFalse(storage.get_reminders())

        storage.DATABASE_PATH = original_path


if __name__ == "__main__":
    unittest.main()
