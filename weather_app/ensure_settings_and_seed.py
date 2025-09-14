import frappe

def execute():

    try:
        dt = frappe.get_doc("DocType", "Weather Settings")
        fns = {f.fieldname for f in dt.fields}
        changed = False
        if "default_city" not in fns:
            dt.append("fields", {
                "fieldname": "default_city",
                "label": "Default City",
                "fieldtype": "Data",
                "default": "Riyadh"
            })
            changed = True
        if changed:
            dt.save(ignore_permissions=True)
    except Exception:
        pass


    try:
        ws = frappe.get_single("Weather Settings")
    except Exception:
        return

    if not (ws.default_city or "").strip():
        ws.default_city = "Riyadh"
        ws.save(ignore_permissions=True)

    city = (ws.default_city or "Riyadh").strip()
    if not frappe.db.exists("Weather", {"city": city}):
        frappe.get_doc({"doctype": "Weather", "city": city}).insert(ignore_permissions=True)
