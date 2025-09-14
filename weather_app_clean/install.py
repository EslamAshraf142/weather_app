# apps/weather_app/weather_app/install.py
import frappe

def after_install():
    """تهيئة أولية بعد تثبيت التطبيق لأول مرة."""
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

    # شغّل أول تحديث فورًا
    try:
        frappe.enqueue("weather_app.tasks.update_weather", queue="short")
    except Exception:
        pass

