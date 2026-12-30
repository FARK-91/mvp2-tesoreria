from datetime import date
from decimal import Decimal
import unittest

from pydantic import ValidationError

from app.erp.models import ErpFiscalDocument, ErpPayment


class TestErpCanonicalModels(unittest.TestCase):
    def test_valid_fiscal_document_and_currency_normalization(self) -> None:
        doc = ErpFiscalDocument(
            erp_id="INV-1001",
            document_type="invoice",
            number="FAC-000123",
            partner_name="Distribuidora Alfa C.A.",
            issue_date=date(2026, 12, 5),
            total_amount=Decimal("2500.50"),
            residual_amount=Decimal("1250.25"),
            currency="ves",
        )
        self.assertEqual(doc.currency, "VES")
        self.assertEqual(doc.total_amount, Decimal("2500.50"))
        self.assertEqual(doc.residual_amount, Decimal("1250.25"))

    def test_valid_payment_and_currency_normalization(self) -> None:
        payment = ErpPayment(
            erp_id="PAY-2001",
            payment_date=date(2026, 12, 6),
            reference="PAG-8891",
            partner_name="Proveedor Beta S.A.",
            journal_name="Banesco VES",
            amount=Decimal("840.00"),
            currency="usd",
        )
        self.assertEqual(payment.currency, "USD")
        self.assertEqual(payment.amount, Decimal("840.00"))

    def test_rejects_invalid_numeric_precision_or_missing_fields(self) -> None:
        with self.assertRaises(ValidationError):
            ErpFiscalDocument(
                erp_id="INV-1002",
                document_type="credit_note",
                number="NC-001",
                partner_name="Cliente X",
                issue_date=date(2026, 12, 5),
                total_amount=Decimal("10.123"),
                residual_amount=Decimal("10.00"),
                currency="USD",
            )

        with self.assertRaises(ValidationError):
            ErpPayment(
                erp_id="PAY-2002",
                payment_date=date(2026, 12, 6),
                reference="",
                partner_name="Proveedor Beta S.A.",
                journal_name="Banesco VES",
                amount=Decimal("100.00"),
                currency="VES",
            )


if __name__ == "__main__":
    unittest.main()
