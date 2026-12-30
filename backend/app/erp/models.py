from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ErpFiscalDocument(BaseModel):
    """Modelo canónico de factura o nota fiscal abierta en el ERP."""

    erp_id: str = Field(min_length=1)
    document_type: Literal["invoice", "credit_note", "debit_note"]
    number: str = Field(min_length=1)
    partner_name: str = Field(min_length=1)
    issue_date: date
    total_amount: Decimal = Field(max_digits=18, decimal_places=2)
    residual_amount: Decimal = Field(max_digits=18, decimal_places=2)
    currency: str = Field(min_length=3, max_length=3)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.strip().upper()


class ErpPayment(BaseModel):
    """Modelo canónico de pago publicado pendiente de cruce bancario en el ERP."""

    erp_id: str = Field(min_length=1)
    payment_date: date
    reference: str = Field(min_length=1)
    partner_name: str = Field(min_length=1)
    journal_name: str = Field(min_length=1)
    amount: Decimal = Field(max_digits=18, decimal_places=2)
    currency: str = Field(min_length=3, max_length=3)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.strip().upper()
