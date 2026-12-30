from datetime import date
from decimal import Decimal
import os
import unittest

from app.erp.odoo_v18_adapter import OdooV18Adapter
from app.erp.port import ErpConnectorPort, ErpUnavailableError


class FakeOdooRpcClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, list]] = []

    def search_read(self, model: str, domain: list, fields: list[str]) -> list[dict]:
        self.calls.append((model, domain))
        if model == "account.move":
            return [
                {
                    "id": 101,
                    "move_type": "out_invoice",
                    "name": "FAC/2026/0001",
                    "partner_id": [10, "Distribuidora Alfa C.A."],
                    "invoice_date": "2026-12-05",
                    "amount_total": "2500.50",
                    "amount_residual": "1250.25",
                    "currency_id": [1, "ves"],
                },
                {
                    "id": 102,
                    "move_type": "out_refund",
                    "name": "NC/2026/0002",
                    "partner_id": [11, "Comercial Delta S.A."],
                    "invoice_date": "2026-12-06",
                    "amount_total": "300.00",
                    "amount_residual": "300.00",
                    "currency_id": [2, "USD"],
                },
            ]
        if model == "account.payment":
            return [
                {
                    "id": 201,
                    "date": "2026-12-06",
                    "ref": "PAG-8891",
                    "partner_id": [12, "Proveedor Beta S.A."],
                    "journal_id": [7, "Banesco VES"],
                    "amount": "840.00",
                    "currency_id": [1, "VES"],
                }
            ]
        return []


class TestOdooV18Adapter(unittest.TestCase):
    def setUp(self) -> None:
        os.environ["ODOO_URL"] = "https://staging.odoo.local"
        os.environ["ODOO_DB"] = "tesoreria_staging"
        os.environ["ODOO_USER"] = "svc_tesoreria"
        os.environ["ODOO_API_KEY"] = "secret-odoo-token"
        os.environ["ODOO_BANK_JOURNAL_ID"] = "7"

    def test_translates_documents_and_payments_filtering_by_journal(self) -> None:
        fake_rpc = FakeOdooRpcClient()
        adapter = OdooV18Adapter.from_env(rpc_client=fake_rpc)
        self.assertIsInstance(adapter, ErpConnectorPort)

        docs = adapter.list_open_fiscal_documents()
        self.assertEqual(len(docs), 2)
        self.assertEqual(docs[0].erp_id, "101")
        self.assertEqual(docs[0].document_type, "invoice")
        self.assertEqual(docs[0].number, "FAC/2026/0001")
        self.assertEqual(docs[0].partner_name, "Distribuidora Alfa C.A.")
        self.assertEqual(docs[0].issue_date, date(2026, 12, 5))
        self.assertEqual(docs[0].total_amount, Decimal("2500.50"))
        self.assertEqual(docs[0].residual_amount, Decimal("1250.25"))
        self.assertEqual(docs[0].currency, "VES")
        self.assertEqual(docs[1].document_type, "credit_note")

        payments = adapter.list_pending_payments()
        self.assertEqual(len(payments), 1)
        self.assertEqual(payments[0].erp_id, "201")
        self.assertEqual(payments[0].reference, "PAG-8891")
        self.assertEqual(payments[0].journal_name, "Banesco VES")
        self.assertEqual(payments[0].amount, Decimal("840.00"))
        self.assertEqual(payments[0].currency, "VES")

        payment_call = next(domain for model, domain in fake_rpc.calls if model == "account.payment")
        self.assertIn(("journal_id", "=", 7), payment_call)

    def test_raises_safe_erp_unavailable_error_when_odoo_fails(self) -> None:
        class FailingRpcClient:
            def search_read(self, model: str, domain: list, fields: list[str]) -> list[dict]:
                raise ConnectionError(
                    "xmlrpc fault at https://staging.odoo.local with key secret-odoo-token"
                )

        adapter = OdooV18Adapter.from_env(rpc_client=FailingRpcClient())
        with self.assertRaises(ErpUnavailableError) as ctx_docs:
            adapter.list_open_fiscal_documents()
        self.assertNotIn("secret-odoo-token", str(ctx_docs.exception))
        self.assertNotIn("xmlrpc", str(ctx_docs.exception).lower())

        with self.assertRaises(ErpUnavailableError) as ctx_pay:
            adapter.list_pending_payments()
        self.assertNotIn("secret-odoo-token", str(ctx_pay.exception))
        self.assertNotIn("xmlrpc", str(ctx_pay.exception).lower())


if __name__ == "__main__":
    unittest.main()
