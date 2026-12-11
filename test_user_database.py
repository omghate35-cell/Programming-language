import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from user_database import record_google_login


class GoogleUserDatabaseTests(unittest.TestCase):
    def test_records_and_updates_google_user_without_duplicate_accounts(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "users.sqlite3"
            record_google_login(
                subject="google-subject",
                email="first@example.com",
                name="First Name",
                picture="https://example.com/first.png",
                database_path=database_path,
            )
            record_google_login(
                subject="google-subject",
                email="updated@example.com",
                name="Updated Name",
                picture=None,
                database_path=database_path,
            )

            with closing(sqlite3.connect(database_path)) as connection:
                row = connection.execute(
                    """
                    SELECT email, name, picture_url, login_type,
                           created_at, last_login_at, login_count
                    FROM users WHERE google_subject = ?
                    """,
                    ("google-subject",),
                ).fetchone()
                count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]

        self.assertEqual(count, 1)
        self.assertEqual(row[:4], ("updated@example.com", "Updated Name", None, "google"))
        self.assertEqual(row[6], 2)
        self.assertTrue(row[4])
        self.assertTrue(row[5])

    def test_rejects_missing_google_subject(self):
        with self.assertRaisesRegex(ValueError, "subject is required"):
            record_google_login(
                subject="",
                email=None,
                name=None,
                picture=None,
            )


if __name__ == "__main__":
    unittest.main()
