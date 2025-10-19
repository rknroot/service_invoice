"""Service Invoice DocType wrapper."""
from __future__ import annotations

import importlib
import inspect

purchase_invoice_module = importlib.import_module(
    "erpnext.accounts.doctype.purchase_invoice.purchase_invoice"
)


class ServiceInvoice(purchase_invoice_module.PurchaseInvoice):
    """Service Invoice shares behaviour with Purchase Invoice."""

    pass


__all__ = ["ServiceInvoice"]

for name, attribute in inspect.getmembers(purchase_invoice_module):
    if name.startswith("_") or name == "PurchaseInvoice":
        continue
    globals()[name] = attribute  # type: ignore[assignment]
    __all__.append(name)
