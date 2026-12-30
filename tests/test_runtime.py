import csv
import importlib.util
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import types
import unittest
from contextlib import closing
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _test_environment():
    env = os.environ.copy()
    env.update(
        {
            "API_KEY": "test-only-not-a-real-key",
            "BASE_URL": "https://example.invalid/v1",
            "MODEL_NAME": "test-model",
        }
    )
    return env


def _run_python(script):
    return subprocess.run(
        [sys.executable, "-c", script],
        cwd=PROJECT_ROOT,
        env=_test_environment(),
        capture_output=True,
        text=True,
        check=False,
    )


def _load_isolated_database(module_name):
    temp_dir = tempfile.TemporaryDirectory(prefix="strategic-mind-db-test-")
    project = Path(temp_dir.name)
    app_dir = project / "app"
    app_dir.mkdir()
    copied_source = app_dir / "database.py"
    shutil.copy2(PROJECT_ROOT / "app" / "database.py", copied_source)

    spec = importlib.util.spec_from_file_location(module_name, copied_source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(module_name, None)
        temp_dir.cleanup()
        raise
    return temp_dir, module


class RuntimeImportTests(unittest.TestCase):
    def _database_stub_script(self, module_import):
        return f"""
import sys, types
stub = types.ModuleType('app.database')
for name in (
    'initialize_database', 'save_decision', 'get_recent_decisions',
    'get_decision', 'update_decision', 'delete_decision'
):
    setattr(stub, name, lambda *args, **kwargs: None)
sys.modules['app.database'] = stub
{module_import}
"""

    def test_cli_module_imports_with_internal_agent_module(self):
        result = _run_python("import app.main")
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def test_dashboard_module_imports_with_internal_agent_module(self):
        result = _run_python(self._database_stub_script("import dashboard"))
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def test_monitoring_module_imports_without_network_access(self):
        result = _run_python(
            "import monitoring.monitor as monitor; "
            "watchlist = monitor.load_watchlist(); "
            "assert {'industries', 'companies', 'countries', 'topics'} <= watchlist.keys()"
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def test_api_probe_import_does_not_construct_a_client(self):
        script = r"""
import openai
class ForbiddenClient:
    def __init__(self, *args, **kwargs):
        raise AssertionError('OpenAI client constructed during import')
openai.OpenAI = ForbiddenClient
import test_api
"""
        result = _run_python(script)
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)


class DatabaseTests(unittest.TestCase):
    def test_initialize_database_migrates_legacy_table_before_indexing(self):
        temp_dir, database = _load_isolated_database("strategic_mind_legacy_db_test")
        self.addCleanup(temp_dir.cleanup)
        self.addCleanup(sys.modules.pop, "strategic_mind_legacy_db_test", None)

        legacy_path = Path(temp_dir.name) / "legacy.db"
        with closing(sqlite3.connect(legacy_path)) as conn:
            conn.execute(
                "CREATE TABLE decisions "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, question TEXT)"
            )
            conn.commit()

        database.DB_PATH = legacy_path
        database.initialize_database()
        with closing(sqlite3.connect(legacy_path)) as conn:
            columns = {
                row[1] for row in conn.execute("PRAGMA table_info(decisions)")
            }
        self.assertTrue(
            {"id", "created_at", "question", "analysis", "decision", "assumptions"}
            <= columns
        )

    def test_decision_crud_round_trip_uses_isolated_database(self):
        temp_dir, database = _load_isolated_database("strategic_mind_crud_db_test")
        self.addCleanup(temp_dir.cleanup)
        self.addCleanup(sys.modules.pop, "strategic_mind_crud_db_test", None)

        database.DB_PATH = Path(temp_dir.name) / "crud.db"
        database.initialize_database()
        record_id = database.save_decision("question", "analysis", "hold", "assumption")

        record = database.get_decision(record_id)
        self.assertEqual(record[2:], ("question", "analysis", "hold"))
        self.assertEqual(database.get_recent_decisions(1)[0][0], record_id)
        self.assertEqual(database.count_decisions(), 1)
        self.assertTrue(database.update_decision(record_id, "updated", "new analysis", "go"))
        self.assertEqual(database.get_decision(record_id)[2:], ("updated", "new analysis", "go"))
        self.assertTrue(database.delete_decision(record_id))
        self.assertIsNone(database.get_decision(record_id))
        self.assertEqual(database.count_decisions(), 0)

    def test_backup_export_and_clear_preserve_data_in_backup(self):
        temp_dir, database = _load_isolated_database("strategic_mind_export_db_test")
        self.addCleanup(temp_dir.cleanup)
        self.addCleanup(sys.modules.pop, "strategic_mind_export_db_test", None)

        database.DB_PATH = Path(temp_dir.name) / "records" / "test.db"
        database.initialize_database()
        record_id = database.save_decision("question", "analysis", "hold")

        export_path = database.export_decisions_csv()
        with export_path.open(encoding="utf-8-sig", newline="") as file:
            exported_rows = list(csv.reader(file))
        self.assertEqual(
            exported_rows[0][:5],
            ["id", "created_at", "question", "analysis", "decision"],
        )
        self.assertEqual(exported_rows[1][0], str(record_id))

        backup_path = database.clear_all_decisions()
        self.assertTrue(backup_path.exists())
        self.assertEqual(database.count_decisions(), 0)
        with closing(sqlite3.connect(backup_path)) as backup:
            backup_count = backup.execute(
                "SELECT COUNT(*) FROM decisions"
            ).fetchone()[0]
        self.assertEqual(backup_count, 1)


if __name__ == "__main__":
    unittest.main()
