
import sqlite3
import csv
from contextlib import contextmanager

from pathlib import Path
from datetime import datetime


# ==========================================
# 1. 데이터베이스 경로 설정
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RECORDS_DIR = BASE_DIR / "records"

DB_PATH = RECORDS_DIR / "strategic_mind.db"


# ==========================================
# 2. 데이터베이스 연결
# ==========================================

@contextmanager
def get_connection():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )

    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        yield conn
    finally:
        conn.close()


# ==========================================
# 3. 데이터베이스 초기화
# ==========================================

def initialize_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS decisions (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                created_at TEXT NOT NULL,

                question TEXT NOT NULL,

                analysis TEXT,

                decision TEXT DEFAULT '',

                assumptions TEXT DEFAULT ''

            )
        """)

        _migrate_decision_columns(conn)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_decisions_created_at
            ON decisions(created_at)
        """)

        conn.commit()


# ==========================================
# 4. 컬럼 자동 보완
# ==========================================

def _migrate_decision_columns(conn):
    columns = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(decisions)").fetchall()
    }

    migrations = {
        "created_at": "TEXT",
        "question": "TEXT",
        "analysis": "TEXT",
        "decision": "TEXT DEFAULT ''",
        "assumptions": "TEXT DEFAULT ''",
    }

    for column, definition in migrations.items():
        if column not in columns:
            conn.execute(
                f"ALTER TABLE decisions ADD COLUMN {column} {definition}"
            )


def migrate_database():
    with get_connection() as conn:
        _migrate_decision_columns(conn)


# ==========================================
# 5. 신규 의사결정 기록 저장
# ==========================================

def save_decision(
    question,
    analysis,
    decision="",
    assumptions=""
):

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with get_connection() as conn:

        cursor = conn.execute(
            """
            INSERT INTO decisions (
                created_at,
                question,
                analysis,
                decision,
                assumptions
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                created_at,
                question,
                analysis,
                decision,
                assumptions
            )
        )

        record_id = cursor.lastrowid

        conn.commit()

        return record_id


# ==========================================
# 6. 전체 기록 조회
# ==========================================

def get_recent_decisions(limit=100):

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT
                id,
                created_at,
                question,
                analysis,
                decision
            FROM decisions
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        # 기존 dashboard.py의 튜플 인덱스 사용과 호환
        return [tuple(row) for row in rows]


# ==========================================
# 7. 특정 기록 조회
# ==========================================

def get_decision(record_id):

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT
                id,
                created_at,
                question,
                analysis,
                decision
            FROM decisions
            WHERE id = ?
            """,
            (record_id,)
        ).fetchone()

        return tuple(row) if row else None


# ==========================================
# 8. 기록 수정
# ==========================================

def update_decision(
    record_id,
    question,
    analysis,
    decision=""
):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            UPDATE decisions
            SET
                question = ?,
                analysis = ?,
                decision = ?
            WHERE id = ?
            """,
            (
                question,
                analysis,
                decision,
                record_id
            )
        )

        conn.commit()

        return cursor.rowcount > 0


# ==========================================
# 9. 기록 삭제
# ==========================================

def delete_decision(record_id):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            DELETE FROM decisions
            WHERE id = ?
            """,
            (record_id,)
        )

        conn.commit()

        return cursor.rowcount > 0


# ==========================================
# 10. 전체 기록 개수
# ==========================================

def count_decisions():

    with get_connection() as conn:

        result = conn.execute(
            """
            SELECT COUNT(*)
            FROM decisions
            """
        ).fetchone()

        return result[0]


# ==========================================
# 11. 데이터베이스 백업
# ==========================================

def backup_database():

    if not DB_PATH.exists():

        raise FileNotFoundError(
            "데이터베이스 파일이 없습니다."
        )

    backup_dir = BASE_DIR / "backups"

    backup_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    backup_path = (
        backup_dir /
        f"strategic_mind_{timestamp}.db"
    )

    # SQLite 백업 API 사용
    with get_connection() as source:

        backup_conn = sqlite3.connect(
            str(backup_path)
        )

        try:
            source.backup(backup_conn)
        finally:
            backup_conn.close()

    return backup_path


# ==========================================
# 12. CSV 내보내기
# ==========================================

def export_decisions_csv():

    export_dir = BASE_DIR / "exports"

    export_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    export_path = (
        export_dir /
        f"decisions_{timestamp}.csv"
    )

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT *
            FROM decisions
            ORDER BY id DESC
            """
        ).fetchall()

        columns = [
            item["name"]
            for item in conn.execute(
                "PRAGMA table_info(decisions)"
            ).fetchall()
        ]

    with open(
        export_path,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow(columns)

        writer.writerows(
            [tuple(row) for row in rows]
        )

    return export_path


# ==========================================
# 13. 데이터베이스 초기화
# ==========================================

def clear_all_decisions():

    backup_path = backup_database()

    with get_connection() as conn:

        conn.execute(
            "DELETE FROM decisions"
        )

        conn.execute(
            "DELETE FROM sqlite_sequence "
            "WHERE name = 'decisions'"
        )

        conn.commit()

    return backup_path



