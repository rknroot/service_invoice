"""Dashboard configuration for Service Invoice."""
from __future__ import annotations

from erpnext.accounts.doctype.purchase_invoice.purchase_invoice_dashboard import (  # type: ignore
    get_data as purchase_invoice_get_data,
)


def get_data():
    """Proxy to the Purchase Invoice dashboard configuration."""

    return purchase_invoice_get_data()
