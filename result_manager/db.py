"""SQLite storage for students, subjects, and marks."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from result_manager.auth import hash_password, verify_password
from result_manager.grades import summarize

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "results.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT NOT NULL,
    name TEXT NOT NULL,
    class_name TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_student_roll
    ON students(lower(roll_no));

CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_subject_name
    ON subjects(lower(name));

CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    subject_id INTEGER NOT NULL REFERENCES subjects(id),
    score REAL NOT NULL CHECK (score >= 0 AND score <= 100),
    UNIQUE (student_id, subject_id)
);

CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    username TEXT NOT NULL,
    email TEXT NOT NULL,
    password_hash TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_user_username
    ON users(lower(username));

CREATE UNIQUE INDEX IF NOT EXISTS idx_user_email
    ON users(lower(email));
"""

_SAMPLE = (
    {
        "roll_no": "R001",
        "name": "Asha Koirala",
        "class_name": "Grade 10",
        "marks": {
            "Mathematics": 92,
            "English": 88,
            "Science": 85,
            "Computer": 90,
            "Social Studies": 78,
        },
    },
    {
        "roll_no": "R002",
        "name": "Rajan Thapa",
        "class_name": "Grade 10",
        "marks": {
            "Mathematics": 55,
            "English": 48,
            "Science": 62,
            "Computer": 70,
            "Social Studies": 38,
        },
    },
    {
        "roll_no": "R003",
        "name": "Maya Gurung",
        "class_name": "Grade 11",
        "marks": {
            "Mathematics": 76,
            "English": 81,
            "Science": 69,
            "Computer": 74,
            "Social Studies": 80,
        },
    },
)


def like_pattern(term: str) -> str:
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


class Database:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or DB_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(_SCHEMA)
        self.conn.commit()
        self._seed_if_needed()

    def close(self) -> None:
        self.conn.close()

    def _all(self, sql: str, params: tuple = ()) -> list[dict]:
        return [dict(row) for row in self.conn.execute(sql, params).fetchall()]

    def _one(self, sql: str, params: tuple = ()) -> dict | None:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row else None

    def _seed_if_needed(self) -> None:
        existing = self.conn.execute(
            "SELECT value FROM meta WHERE key = 'seeded'"
        ).fetchone()
        if existing:
            return
        try:
            for student in _SAMPLE:
                cursor = self.conn.execute(
                    """
                    INSERT INTO students (roll_no, name, class_name)
                    VALUES (?, ?, ?)
                    """,
                    (student["roll_no"], student["name"], student["class_name"]),
                )
                student_id = cursor.lastrowid
                for subject, score in student["marks"].items():
                    subject_id = self._ensure_subject(subject)
                    self.conn.execute(
                        """
                        INSERT INTO marks (student_id, subject_id, score)
                        VALUES (?, ?, ?)
                        """,
                        (student_id, subject_id, score),
                    )
            self.conn.execute(
                "INSERT INTO meta (key, value) VALUES ('seeded', '1')"
            )
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def _ensure_subject(self, name: str) -> int:
        cleaned = " ".join(name.split())
        row = self.conn.execute(
            "SELECT id FROM subjects WHERE lower(name) = lower(?)",
            (cleaned,),
        ).fetchone()
        if row:
            return int(row["id"])
        cursor = self.conn.execute(
            "INSERT INTO subjects (name) VALUES (?)",
            (cleaned,),
        )
        return int(cursor.lastrowid)

    def add_student(self, roll_no: str, name: str, class_name: str) -> int:
        cursor = self.conn.execute(
            """
            INSERT INTO students (roll_no, name, class_name)
            VALUES (?, ?, ?)
            """,
            (roll_no.strip(), name.strip(), class_name.strip()),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def update_student(
        self, student_id: int, roll_no: str, name: str, class_name: str
    ) -> None:
        self.conn.execute(
            """
            UPDATE students
            SET roll_no = ?, name = ?, class_name = ?
            WHERE id = ?
            """,
            (roll_no.strip(), name.strip(), class_name.strip(), student_id),
        )
        self.conn.commit()

    def delete_student(self, student_id: int) -> None:
        self.conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        self.conn.commit()

    def list_students(self, search: str = "") -> list[dict]:
        sql = "SELECT id, roll_no, name, class_name FROM students"
        params: tuple = ()
        term = search.strip()
        if term:
            pattern = like_pattern(term)
            sql += """
                WHERE roll_no LIKE ? ESCAPE '\\'
                   OR name LIKE ? ESCAPE '\\'
                   OR class_name LIKE ? ESCAPE '\\'
            """
            params = (pattern, pattern, pattern)
        sql += " ORDER BY class_name, roll_no"
        return self._all(sql, params)

    def list_classes(self) -> list[str]:
        rows = self.conn.execute(
            """
            SELECT DISTINCT class_name
            FROM students
            ORDER BY class_name
            """
        ).fetchall()
        return [row["class_name"] for row in rows]

    def set_mark(self, student_id: int, subject_name: str, score: float) -> None:
        subject_id = self._ensure_subject(subject_name)
        self.conn.execute(
            """
            INSERT INTO marks (student_id, subject_id, score)
            VALUES (?, ?, ?)
            ON CONFLICT(student_id, subject_id)
            DO UPDATE SET score = excluded.score
            """,
            (student_id, subject_id, score),
        )
        self.conn.commit()

    def delete_mark(self, mark_id: int) -> None:
        self.conn.execute("DELETE FROM marks WHERE id = ?", (mark_id,))
        self.conn.commit()

    def marks_for_student(self, student_id: int) -> list[dict]:
        return self._all(
            """
            SELECT m.id, s.name AS subject, m.score
            FROM marks m
            JOIN subjects s ON s.id = m.subject_id
            WHERE m.student_id = ?
            ORDER BY s.name
            """,
            (student_id,),
        )

    def results(self, search: str = "", class_name: str = "") -> list[dict]:
        sql = """
            SELECT
                st.id,
                st.roll_no,
                st.name,
                st.class_name,
                m.score AS score
            FROM students st
            LEFT JOIN marks m ON m.student_id = st.id
        """
        clauses: list[str] = []
        params: list[str] = []
        term = search.strip()
        if term:
            pattern = like_pattern(term)
            clauses.append(
                """(
                    st.roll_no LIKE ? ESCAPE '\\'
                    OR st.name LIKE ? ESCAPE '\\'
                    OR st.class_name LIKE ? ESCAPE '\\'
                )"""
            )
            params.extend((pattern, pattern, pattern))
        if class_name and class_name != "All":
            clauses.append("st.class_name = ?")
            params.append(class_name)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY st.class_name, st.roll_no, st.id"

        grouped: dict[int, dict] = {}
        for row in self.conn.execute(sql, params):
            record = grouped.get(row["id"])
            if record is None:
                record = {
                    "id": row["id"],
                    "roll_no": row["roll_no"],
                    "name": row["name"],
                    "class_name": row["class_name"],
                    "scores": [],
                }
                grouped[row["id"]] = record
            if row["score"] is not None:
                record["scores"].append(float(row["score"]))

        results = []
        for record in grouped.values():
            summary = summarize(record.pop("scores"))
            record.update(summary)
            results.append(record)
        return results

    def add_user(
        self, name: str, username: str, email: str, password: str
    ) -> int:
        cursor = self.conn.execute(
            """
            INSERT INTO users (name, username, email, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (
                name.strip(),
                username.strip(),
                email.strip().lower(),
                hash_password(password),
            ),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def find_user(self, username_or_email: str) -> dict | None:
        key = username_or_email.strip()
        return self._one(
            """
            SELECT id, name, username, email, password_hash
            FROM users
            WHERE lower(username) = lower(?)
               OR lower(email) = lower(?)
            """,
            (key, key),
        )

    def authenticate(self, username_or_email: str, password: str) -> dict | None:
        user = self.find_user(username_or_email)
        if user is None:
            return None
        if not verify_password(password, user["password_hash"]):
            return None
        return {
            "id": user["id"],
            "name": user["name"],
            "username": user["username"],
            "email": user["email"],
        }

    def username_taken(self, username: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM users WHERE lower(username) = lower(?)",
            (username.strip(),),
        ).fetchone()
        return row is not None

    def email_taken(self, email: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM users WHERE lower(email) = lower(?)",
            (email.strip().lower(),),
        ).fetchone()
        return row is not None

    def result_overview(self) -> dict[str, int]:
        rows = self.results()
        passed = sum(1 for row in rows if row["status"] == "Pass")
        failed = sum(1 for row in rows if row["status"] == "Fail")
        unmarked = sum(1 for row in rows if row["status"] == "No marks")
        return {
            "students": len(rows),
            "passed": passed,
            "failed": failed,
            "unmarked": unmarked,
        }
