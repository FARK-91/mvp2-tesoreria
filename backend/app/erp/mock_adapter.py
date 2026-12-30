from datetime import date
from decimal import Decimal

from app.erp.models import ErpFiscalDocument, ErpPayment


class MockErpAdapter:
    """Adaptador simulado para pruebas de contrato de ErpConnectorPort."""

    def __init__(
        self,
        documents: list[ErpFiscalDocument] | None = None,
        payments: list[ErpPayment] | None = None,
    ) -> None:
        self._documents = documents if documents is not None else [
            ErpFiscalDocument(
                erp_id="INV-1001",
                document_type="invoice",
                number="FAC-000123",
                partner_name="Distribuidora Alfa C.A.",
                issue_date=date(2026, 12, 5),
                total_amount=Decimal("2500.50"),
                residual_amount=Decimal("1250.25"),
                currency="VES",
            ),
            ErpFiscalDocument(
                erp_id="NC-1002",
                document_type="credit_note",
                number="NC-000015",
                partner_name="Comercial Delta S.A.",
                issue_date=date(2026, 12, 6),
                total_amount=Decimal("300.00"),
                residual_amount=Decimal("300.00"),
                currency="USD",
            ),
        ]
        self._payments = payments if payments is not None else [
            ErpPayment(
                erp_id="PAY-2001",
                payment_date=date(2026, 12, 6),
                reference="PAG-8891",
                partner_name="Proveedor Beta S.A.",
                journal_name="Banesco VES",
                amount=Decimal("840.00"),
                currency="VES",
            ),
        ]

    def list_open_fiscal_documents(self) -> list[ErpFiscalDocument]:
        return list(self._documents)

    def list_pending_payments(self) -> list[ErpPayment]:
        return list(self._payments)
