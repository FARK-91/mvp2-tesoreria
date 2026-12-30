import subprocess
import unittest


def run_psql(user: str, sql: str) -> subprocess.CompletedProcess[str]:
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
            "-c",
            sql,
        ],
        text=True,
        capture_output=True,
        check=False,
    )


class TestDbPermissions(unittest.TestCase):
    def test_svc_webapp_has_select_only_on_ingestion(self) -> None:
        can_select = run_psql("svc_webapp", "SELECT count(*) FROM ingestion.bank_movements;")
        self.assertEqual(can_select.returncode, 0, can_select.stderr)

        cannot_insert = run_psql(
            "svc_webapp",
            "INSERT INTO ingestion.bank_movements "
            "(bank_account_number, movement_date, reference, description, amount, currency, movement_type, dedup_hash) "
            "VALUES ('0134', '2026-12-01', 'R1', 'Test', 1.00, 'VES', 'credit', repeat('a', 64));",
        )
        self.assertNotEqual(cannot_insert.returncode, 0)
        self.assertIn("permission denied", cannot_insert.stderr.lower())


if __name__ == "__main__":
    unittest.main()
