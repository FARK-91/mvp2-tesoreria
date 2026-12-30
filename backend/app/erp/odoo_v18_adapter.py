from datetime import date
from decimal import Decimal
import os
from typing import Any
from xmlrpc import client as xmlrpc_client

from app.erp.models import ErpFiscalDocument, ErpPayment
from app.erp.port import ErpUnavailableError

_MOVE_TYPE_MAP = {
    "out_invoice": "invoice",
    "in_invoice": "invoice",
    "out_refund": "credit_note",
    "in_refund": "credit_note",
    "debit_note": "debit_note",
}


class _XmlRpcClient:
    def __init__(self, url: str, db: str, user: str, api_key: str) -> None:
        self._url = url.rstrip("/")
        self._db = db
        self._user = user
        self._api_key = api_key

    def search_read(self, model: str, domain: list, fields: list[str]) -> list[dict]:
        common = xmlrpc_client.ServerProxy(f"{self._url}/xmlrpc/2/common")
        uid = common.authenticate(self._db, self._user, self._api_key, {})
        models = xmlrpc_client.ServerProxy(f"{self._url}/xmlrpc/2/object")
        return models.execute_kw(
            self._db, uid, self._api_key, model, "search_read", [domain], {"fields": fields}
        )


def _many2one_name(value: Any) -> str:
    if isinstance(value, (list, tuple)) and len(value) >= 2:
        return str(value[1])
    return str(value or "")


class OdooV18Adapter:
    """Adaptador de solo lectura para Odoo v18 Staging detrás de ErpConnectorPort."""

    def __init__(self, rpc_client: Any, bank_journal_id: int | None = None) -> None:
        self._rpc = rpc_client
        self._bank_journal_id = bank_journal_id

    @classmethod
    def from_env(cls, rpc_client: Any | None = None) -> "OdooV18Adapter":
        journal_raw = os.environ.get("ODOO_BANK_JOURNAL_ID", "").strip()
        journal_id = int(journal_raw) if journal_raw else None
        if rpc_client is None:
            rpc_client = _XmlRpcClient(
                url=os.environ.get("ODOO_URL", ""),
                db=os.environ.get("ODOO_DB", ""),
                user=os.environ.get("ODOO_USER", ""),
                api_key=os.environ.get("ODOO_API_KEY", ""),
            )
        return cls(rpc_client=rpc_client, bank_journal_id=journal_id)

    def _safe_search_read(self, model: str, domain: list, fields: list[str]) -> list[dict]:
        try:
            return self._rpc.search_read(model, domain, fields)
        except Exception:
            raise ErpUnavailableError(
                "El ERP no está disponible en este momento. Intente nuevamente."
            ) from None

    def list_open_fiscal_documents(self) -> list[ErpFiscalDocument]:
        domain = [
            ("state", "=", "posted"),
            ("payment_state", "in", ["not_paid", "partial"]),
            ("move_type", "in", list(_MOVE_TYPE_MAP.keys())),
        ]
        fields = [
            "id", "move_type", "name", "partner_id",
            "invoice_date", "amount_total", "amount_residual", "currency_id",
        ]
        rows = self._safe_search_read("account.move", domain, fields)
        return [
            ErpFiscalDocument(
                erp_id=str(row["id"]),
                document_type=_MOVE_TYPE_MAP.get(row["move_type"], "invoice"),
                number=str(row["name"]),
                partner_name=_many2one_name(row.get("partner_id")),
                issue_date=date.fromisoformat(str(row["invoice_date"])),
                total_amount=Decimal(str(row["amount_total"])).quantize(Decimal("0.01")),
                residual_amount=Decimal(str(row["amount_residual"])).quantize(Decimal("0.01")),
                currency=_many2one_name(row.get("currency_id")),
            )
            for row in rows
        ]

    def list_pending_payments(self) -> list[ErpPayment]:
        domain: list = [("state", "=", "posted"), ("is_matched", "=", False)]
        if self._bank_journal_id is not None:
            domain.append(("journal_id", "=", self._bank_journal_id))
        fields = ["id", "date", "ref", "partner_id", "journal_id", "amount", "currency_id"]
        rows = self._safe_search_read("account.payment", domain, fields)
        return [
            ErpPayment(
                erp_id=str(row["id"]),
                payment_date=date.fromisoformat(str(row["date"])),
                reference=str(row.get("ref") or row["id"]),
                partner_name=_many2one_name(row.get("partner_id")),
                journal_name=_many2one_name(row.get("journal_id")),
                amount=Decimal(str(row["amount"])).quantize(Decimal("0.01")),
                currency=_many2one_name(row.get("currency_id")),
            )
            for row in rows
        ]
