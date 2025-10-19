from __future__ import annotations

from frappe import _


def get_data():
    return [
        {
            "module_name": "Service Invoice",
            "color": "grey",
            "icon": "octicon octicon-file-text",
            "type": "module",
            "label": _("Service Invoice"),
        }
    ]
