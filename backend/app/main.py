from decimal import Decimal
import hashlib
import hmac
import os
import secrets

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from app.erp.mock_adapter import MockErpAdapter
from app.erp.odoo_v18_adapter import OdooV18Adapter
from app.erp.port import ErpConnectorPort, ErpUnavailableError

app = FastAPI(title="Avanza Motor — Track B API")

SESSIONS: set[str] = set()
ERP_CONNECTOR: ErpConnectorPort | None = None

MOVEMENTS_STORE: list[dict] = [
    {
        "movement_date": "2026-12-01",
        "bank_account_number": "0134-0001-01-0001234567",
        "reference": "REF-100",
        "description": "Abono cliente ABC",
        "amount": Decimal("1500.75"),
        "currency": "VES",
        "status": "pending",
    },
    {
        "movement_date": "2026-12-02",
        "bank_account_number": "0134-0001-01-0001234567",
        "reference": "REF-101",
        "description": "Pago proveedor XYZ",
        "amount": Decimal("-250.00"),
        "currency": "USD",
        "status": "pending",
    },
    {
        "movement_date": "2026-12-02",
        "bank_account_number": "0134-0001-01-0001234567",
        "reference": "REF-102",
        "description": "Movimiento ya conciliado",
        "amount": Decimal("90.00"),
        "currency": "VES",
        "status": "reconciled",
    },
]


class LoginRequest(BaseModel):
    username: str
    password: str


def _verify_credentials(username: str, password: str) -> bool:
    if not password:
        return False

    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        import psycopg

        with psycopg.connect(database_url) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT password_hash FROM reconciliation.users WHERE username = %s",
                    (username,),
                )
                row = cur.fetchone()
        if not row:
            return False
        candidate_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return hmac.compare_digest(candidate_hash, row[0])

    expected_user = os.environ.get("ANALYST_USERNAME", "analista")
    expected_pass = os.environ.get("ANALYST_PASSWORD", "")
    if not expected_pass:
        return False
    return hmac.compare_digest(username, expected_user) and hmac.compare_digest(
        password, expected_pass
    )


def _load_pending_movements() -> list[dict]:
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        import psycopg

        with psycopg.connect(database_url) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT movement_date, bank_account_number, reference, description, "
                    "amount, currency, status "
                    "FROM ingestion.bank_movements "
                    "WHERE status = 'pending' "
                    "ORDER BY movement_date, id"
                )
                rows = cur.fetchall()
        return [
            {
                "movement_date": row[0].isoformat(),
                "bank_account_number": row[1],
                "reference": row[2],
                "description": row[3],
                "amount": f"{Decimal(row[4]):.2f}",
                "currency": row[5].strip().upper(),
                "status": row[6],
            }
            for row in rows
        ]

    return [
        {**item, "amount": f"{item['amount']:.2f}"}
        for item in MOVEMENTS_STORE
        if item["status"] == "pending"
    ]


@app.post("/auth/login")
def login(payload: LoginRequest) -> dict[str, str]:
    if _verify_credentials(payload.username, payload.password):
        token = secrets.token_urlsafe(32)
        SESSIONS.add(token)
        return {"access_token": token, "token_type": "bearer"}

    raise HTTPException(status_code=401, detail="Credenciales inválidas")


@app.get("/movements")
def list_movements(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Sesión requerida")
    token = authorization.removeprefix("Bearer ").strip()
    if token not in SESSIONS:
        raise HTTPException(status_code=401, detail="Sesión inválida")
    return {"movements": _load_pending_movements()}


def _get_erp_connector() -> ErpConnectorPort:
    if ERP_CONNECTOR is not None:
        return ERP_CONNECTOR
    if os.environ.get("ODOO_URL"):
        return OdooV18Adapter.from_env()
    return MockErpAdapter()


@app.get("/erp/documents")
def list_erp_documents(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Sesión requerida")
    token = authorization.removeprefix("Bearer ").strip()
    if token not in SESSIONS:
        raise HTTPException(status_code=401, detail="Sesión inválida")
    try:
        docs = _get_erp_connector().list_open_fiscal_documents()
    except ErpUnavailableError:
        raise HTTPException(
            status_code=503,
            detail="El ERP no está disponible en este momento. Intente nuevamente.",
        )
    return {
        "documents": [
            {
                "erp_id": d.erp_id,
                "document_type": d.document_type,
                "number": d.number,
                "partner_name": d.partner_name,
                "issue_date": d.issue_date.isoformat(),
                "total_amount": f"{d.total_amount:.2f}",
                "residual_amount": f"{d.residual_amount:.2f}",
                "currency": d.currency,
            }
            for d in docs
        ]
    }


@app.get("/erp/payments")
def list_erp_payments(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Sesión requerida")
    token = authorization.removeprefix("Bearer ").strip()
    if token not in SESSIONS:
        raise HTTPException(status_code=401, detail="Sesión inválida")
    try:
        payments = _get_erp_connector().list_pending_payments()
    except ErpUnavailableError:
        raise HTTPException(
            status_code=503,
            detail="El ERP no está disponible en este momento. Intente nuevamente.",
        )
    return {
        "payments": [
            {
                "erp_id": p.erp_id,
                "payment_date": p.payment_date.isoformat(),
                "reference": p.reference,
                "partner_name": p.partner_name,
                "journal_name": p.journal_name,
                "amount": f"{p.amount:.2f}",
                "currency": p.currency,
            }
            for p in payments
        ]
    }
