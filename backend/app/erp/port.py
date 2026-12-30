from typing import Protocol, runtime_checkable

from app.erp.models import ErpFiscalDocument, ErpPayment


class ErpUnavailableError(Exception):
    """Error seguro cuando el ERP no está disponible (sin credenciales ni detalles técnicos)."""


@runtime_checkable
class ErpConnectorPort(Protocol):
    """Puerto agnóstico al ERP para lectura de documentos fiscales abiertos y pagos pendientes."""

    def list_open_fiscal_documents(self) -> list[ErpFiscalDocument]: ...

    def list_pending_payments(self) -> list[ErpPayment]: ...
