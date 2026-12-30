import unittest

from app.erp.mock_adapter import MockErpAdapter
from app.erp.models import ErpFiscalDocument, ErpPayment
from app.erp.port import ErpConnectorPort


class TestErpConnectorPortContract(unittest.TestCase):
    def test_mock_adapter_satisfies_erp_connector_port(self) -> None:
        adapter: ErpConnectorPort = MockErpAdapter()
        self.assertIsInstance(adapter, ErpConnectorPort)

        documents = adapter.list_open_fiscal_documents()
        payments = adapter.list_pending_payments()

        self.assertGreater(len(documents), 0)
        self.assertGreater(len(payments), 0)
        self.assertTrue(all(isinstance(d, ErpFiscalDocument) for d in documents))
        self.assertTrue(all(isinstance(p, ErpPayment) for p in payments))


if __name__ == "__main__":
    unittest.main()
