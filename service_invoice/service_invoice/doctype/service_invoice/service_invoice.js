frappe.provide("service_invoice.controllers");
frappe.require("erpnext/accounts/doctype/purchase_invoice/purchase_invoice.js");

const FORWARDED_EVENTS = [
  "setup",
  "onload",
  "onload_post_render",
  "refresh",
  "after_save",
  "before_save",
  "validate",
  "before_submit",
  "on_submit",
  "before_cancel",
  "after_cancel",
  "items_on_form_rendered",
  "payment_schedule_on_form_rendered",
  "taxes_on_form_rendered",
  "additional_costs_on_form_rendered",
  "expenses_on_form_rendered",
  "make_dashboard",
  "set_dynamic_labels",
  "set_queries",
  "supplier_address",
  "contact_person",
];

const originalHandlers =
  (frappe.ui.form.handlers && frappe.ui.form.handlers["Purchase Invoice"]) || {};
const forwardedEventNames = Array.from(
  new Set([...FORWARDED_EVENTS, ...Object.keys(originalHandlers)]),
);

const ensureController = (frm) => {
  const controllerClass =
    erpnext?.accounts?.purchase_invoice?.PurchaseInvoiceController ||
    erpnext?.accounts?.PurchaseInvoiceController;
  if (!controllerClass) {
    frappe.throw(__("Purchase Invoice form script could not be loaded."));
  }

  if (!frm.__service_invoice_controller) {
    frm.__service_invoice_controller = new controllerClass({ frm });
  }

  return frm.__service_invoice_controller;
};

const handlers = {};

for (const eventName of forwardedEventNames) {
  handlers[eventName] = function (frm, ...args) {
    const controller = ensureController(frm);
    let result;
    if (typeof controller[eventName] === "function") {
      result = controller[eventName](frm, ...args);
    }

    const handler = originalHandlers[eventName];
    if (typeof handler === "function") {
      const handlerResult = handler(frm, ...args);
      if (typeof handlerResult !== "undefined") {
        result = handlerResult;
      }
    }

    return result;
  };
}

frappe.ui.form.on("Service Invoice", handlers);
