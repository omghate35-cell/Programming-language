"""Persistence for Google-authenticated Titan Lab users."""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


DEFAULT_DATABASE_PATH = Path.home() / ".titan-language-lab" / "users.sqlite3"


def record_google_login(
    *,
    subject: str,
    email: Optional[str],
    name: Optional[str],
    picture: Optional[str],
    database_path: Optional[Path] = None,
) -> None:
    """Create or update a user's Google profile and login metadata."""
    if not subject:
        raise ValueError("A Google account subject is required.")

    path = Path(
        database_path
        or os.environ.get("TITAN_USER_DB", DEFAULT_DATABASE_PATH)
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with closing(sqlite3.connect(path)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    google_subject TEXT PRIMARY KEY,
                    email TEXT,
                    name TEXT,
                    picture_url TEXT,
                    login_type TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_login_at TEXT NOT NULL,
                    login_count INTEGER NOT NULL
                )
                """
            )
            connection.execute(
                """
                INSERT INTO users (
                    google_subject, email, name, picture_url, login_type,
                    created_at, last_login_at, login_count
                )
                VALUES (?, ?, ?, ?, 'google', ?, ?, 1)
                ON CONFLICT(google_subject) DO UPDATE SET
                    email = excluded.email,
                    name = excluded.name,
                    picture_url = excluded.picture_url,
                    login_type = excluded.login_type,
                    last_login_at = excluded.last_login_at,
                    login_count = users.login_count + 1
                """,
                (subject, email, name, picture, timestamp, timestamp),
            )
