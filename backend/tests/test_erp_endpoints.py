import os
import unittest

from app import main as app_main
from app.erp.port import ErpUnavailableError
from tests.test_auth import call_asgi


class TestErpEndpoints(unittest.TestCase):
    def setUp(self) -> None:
        os.environ["ANALYST_USERNAME"] = "analista"
        os.environ["ANALYST_PASSWORD"] = "secreto-test-123"
        os.environ.pop("DATABASE_URL", None)
        app_main.ERP_CONNECTOR = None

    def tearDown(self) -> None:
        app_main.ERP_CONNECTOR = None

    def test_get_erp_documents_without_session_returns_401(self) -> None:
        status, body = call_asgi("GET", "/erp/documents")
        self.assertEqual(status, 401)
        self.assertNotIn("documents", body)

    def test_get_erp_documents_with_session_returns_open_documents_exact_amounts(self) -> None:
        login_status, login_body = call_asgi(
            "POST",
            "/auth/login",
            {"username": "analista", "password": "secreto-test-123"},
        )
        self.assertEqual(login_status, 200)
        token = login_body["access_token"]

        status, body = call_asgi("GET", "/erp/documents", auth_token=token)
        self.assertEqual(status, 200)
        docs = body.get("documents", [])
        self.assertGreater(len(docs), 0)
        for doc in docs:
            for field in (
                "document_type",
                "number",
                "partner_name",
                "issue_date",
                "total_amount",
                "residual_amount",
                "currency",
            ):
                self.assertIn(field, doc)
            self.assertRegex(doc["total_amount"], r"^-?\d+\.\d{2}$")
            self.assertRegex(doc["residual_amount"], r"^-?\d+\.\d{2}$")

    def test_get_erp_payments_without_session_returns_401(self) -> None:
        status, body = call_asgi("GET", "/erp/payments")
        self.assertEqual(status, 401)
        self.assertNotIn("payments", body)

    def test_get_erp_payments_with_session_returns_pending_payments_exact_amounts(self) -> None:
        login_status, login_body = call_asgi(
            "POST",
            "/auth/login",
            {"username": "analista", "password": "secreto-test-123"},
        )
        self.assertEqual(login_status, 200)
        token = login_body["access_token"]

        status, body = call_asgi("GET", "/erp/payments", auth_token=token)
        self.assertEqual(status, 200)
        payments = body.get("payments", [])
        self.assertGreater(len(payments), 0)
        for payment in payments:
            for field in (
                "payment_date",
                "reference",
                "partner_name",
                "journal_name",
                "amount",
                "currency",
            ):
                self.assertIn(field, payment)
            self.assertRegex(payment["amount"], r"^-?\d+\.\d{2}$")

    def test_erp_endpoints_return_503_safe_spanish_message_when_erp_unavailable(self) -> None:
        class DownErpAdapter:
            def list_open_fiscal_documents(self):
                raise ErpUnavailableError(
                    "El ERP no está disponible en este momento. Intente nuevamente."
                )

            def list_pending_payments(self):
                raise ErpUnavailableError(
                    "El ERP no está disponible en este momento. Intente nuevamente."
                )

        login_status, login_body = call_asgi(
            "POST",
            "/auth/login",
            {"username": "analista", "password": "secreto-test-123"},
        )
        self.assertEqual(login_status, 200)
        token = login_body["access_token"]

        app_main.ERP_CONNECTOR = DownErpAdapter()
        for path in ("/erp/documents", "/erp/payments"):
            status, body = call_asgi("GET", path, auth_token=token)
            self.assertEqual(status, 503)
            detail = body.get("detail", "")
            self.assertIn("ERP", detail)
            self.assertNotIn("xmlrpc", detail.lower())
            self.assertNotIn("password", detail.lower())


if __name__ == "__main__":
    unittest.main()
