# apps/weather_app/weather_app/api.py
import frappe
from frappe import _

def _safe_get_default_city():
    try:
        return frappe.db.get_single_value("Weather Settings", "default_city")
    except Exception:
        return None

def _ensure_weather_doc(city: str):
    city = (city or "").strip()
    if city and not frappe.db.exists("Weather", {"city": city}):
        frappe.get_doc({"doctype": "Weather", "city": city}).insert(ignore_permissions=True)

@frappe.whitelist(allow_guest=True)
def get_latest(city=None):

    city = (city or _safe_get_default_city() or "Riyadh").strip()
    _ensure_weather_doc(city)

    row = frappe.db.get_value(
        "Weather",
        {"city": city},
        ["city", "temperature", "humidity", "last_updated_on"],
        order_by="modified desc",
        as_dict=True,
    )
    return row or {"city": city, "temperature": None, "humidity": None, "last_updated_on": None}

@frappe.whitelist()
def set_default_city(city: str):

    frappe.only_for("System Manager")
    city = (city or "").strip()
    if not city:
        frappe.throw(_("City cannot be empty"))
    doc = frappe.get_single("Weather Settings")
    doc.default_city = city
    doc.save(ignore_permissions=True)
    _ensure_weather_doc(city)
    return {"ok": True, "default_city": city}

