-- Seed local de movimientos Banesco (idempotente por dedup_hash).
-- Hashes calculados con shared_contracts.hashing.compute_dedup_hash(..., occurrence_index=0).

INSERT INTO ingestion.bank_movements (
    bank_account_number,
    movement_date,
    reference,
    description,
    amount,
    currency,
    movement_type,
    erp_statement_line_id,
    dedup_hash,
    status
)
VALUES
    (
        '0134-0001-01-0001234567',
        '2026-12-01',
        'REF-100',
        'Abono cliente ABC',
        1500.75,
        'VES',
        'credit',
        NULL,
        '7c8642376a066557ab9170830cf525c0e6a53a77e3a42b4430d1e866cfd2240a',
        'pending'
    ),
    (
        '0134-0001-01-0001234567',
        '2026-12-02',
        'REF-101',
        'Pago proveedor XYZ',
        -250.00,
        'USD',
        'debit',
        'ODOO-STMT-42',
        'a9a4a85c58933b3661e5d05df440635c423388ed56723bd5920f96aff6a3c4ee',
        'pending'
    ),
    (
        '0134-0001-01-0001234567',
        '2026-12-02',
        'REF-102',
        'Movimiento ya conciliado',
        90.00,
        'VES',
        'credit',
        NULL,
        'fe3e3e78a9458b8b782049f9f95cceadf2d91087545fc9b996a188d9a6c2929c',
        'reconciled'
    )
ON CONFLICT (dedup_hash) DO NOTHING;
