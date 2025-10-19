"""Create a Service Invoice DocType based on Purchase Invoice."""
from __future__ import annotations

import copy
from typing import Any

import frappe

REPLACEMENTS = (
    ("Purchase Invoice", "Service Invoice"),
    ("purchase_invoice", "service_invoice"),
    ("PINV", "SINV"),
    ("pinv", "sinv"),
)


def execute() -> None:
    if not frappe.db.exists("DocType", "Purchase Invoice"):
        frappe.throw("Purchase Invoice DocType is required before creating Service Invoice.")

    if frappe.db.exists("DocType", "Service Invoice"):
        return

    _ensure_module_def()

    purchase_invoice = frappe.get_doc("DocType", "Purchase Invoice")
    service_invoice_dict = purchase_invoice.as_dict(no_nulls=False)
    service_invoice_dict = copy.deepcopy(service_invoice_dict)
    service_invoice_dict = _replace_strings(service_invoice_dict)
    service_invoice_dict = _sanitize_metadata(service_invoice_dict, is_root=True)

    service_invoice_dict.update(
        {
            "doctype": "DocType",
            "name": "Service Invoice",
            "module": "Service Invoice",
            "app": "service_invoice",
            "engine": "InnoDB",
        }
    )

    autoname = service_invoice_dict.get("autoname")
    if isinstance(autoname, str):
        service_invoice_dict["autoname"] = autoname.replace("PINV", "SINV")

    service_invoice_doc = frappe.get_doc(service_invoice_dict)

    for field in service_invoice_doc.fields:
        field.parent = "Service Invoice"
        field.parenttype = "DocType"
        field.parentfield = "fields"

    for perm in getattr(service_invoice_doc, "permissions", []) or []:
        perm.parent = "Service Invoice"
        perm.parenttype = "DocType"
        perm.parentfield = "permissions"

    for link in getattr(service_invoice_doc, "links", []) or []:
        if isinstance(link.link_doctype, str) and link.link_doctype == "Purchase Invoice":
            link.link_doctype = "Service Invoice"
        link.parent = "Service Invoice"
        link.parenttype = "DocType"
        link.parentfield = "links"

    if getattr(service_invoice_doc, "list_view_template", None):
        service_invoice_doc.list_view_template = service_invoice_doc.list_view_template.replace(
            "purchase_invoice", "service_invoice"
        )

    service_invoice_doc.flags.ignore_permissions = True
    service_invoice_doc.flags.ignore_mandatory = True
    service_invoice_doc.flags.ignore_links = True

    service_invoice_doc.insert()
    frappe.clear_cache(doctype="Service Invoice")


def _replace_strings(data: Any) -> Any:
    if isinstance(data, str):
        for old, new in REPLACEMENTS:
            data = data.replace(old, new)
        return data

    if isinstance(data, list):
        return [_replace_strings(item) for item in data]

    if isinstance(data, dict):
        return {key: _replace_strings(value) for key, value in data.items()}

    return data


def _sanitize_metadata(data: Any, *, is_root: bool = False) -> Any:
    if isinstance(data, list):
        return [_sanitize_metadata(item, is_root=False) for item in data]

    if isinstance(data, dict):
        sanitized = {}
        for key, value in data.items():
            if key in {"creation", "modified", "modified_by", "owner", "_liked_by", "_comments"}:
                continue
            if key == "name" and not is_root:
                continue
            if key in {"parent", "parentfield", "parenttype", "docstatus", "idx"}:
                continue
            sanitized[key] = _sanitize_metadata(value, is_root=False)
        return sanitized

    return data


def _ensure_module_def() -> None:
    if frappe.db.exists("Module Def", "Service Invoice"):
        return

    module_def = frappe.new_doc("Module Def")
    module_def.module_name = "Service Invoice"
    module_def.app = "service_invoice"
    module_def.save(ignore_permissions=True)
