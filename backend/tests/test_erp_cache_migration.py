from pathlib import Path
import subprocess
import unittest


MIGRATION_PATH = Path(__file__).resolve().parent.parent / "sql" / "002_erp_cache.sql"


def _psql(user: str, sql: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "docker",
            "compose",
            "exec",
            "-T",
            "db",
            "psql",
            "-v",
            "ON_ERROR_STOP=1",
            "-U",
            user,
            "-d",
            "tesoreria",
        ],
        input=sql,
        text=True,
        capture_output=True,
        check=False,
    )


class TestErpCacheMigration(unittest.TestCase):
    def test_migration_creates_erp_cache_tables_with_svc_webapp_permissions(self) -> None:
        self.assertTrue(MIGRATION_PATH.exists(), f"Falta {MIGRATION_PATH}")

        applied = _psql("postgres", MIGRATION_PATH.read_text(encoding="utf-8"))
        self.assertEqual(applied.returncode, 0, applied.stderr)

        check_docs = _psql(
            "svc_webapp",
            "SELECT count(*) FROM reconciliation.erp_fiscal_documents;",
        )
        self.assertEqual(check_docs.returncode, 0, check_docs.stderr)

        check_payments = _psql(
            "svc_webapp",
            "SELECT count(*) FROM reconciliation.erp_payments;",
        )
        self.assertEqual(check_payments.returncode, 0, check_payments.stderr)


if __name__ == "__main__":
    unittest.main()
