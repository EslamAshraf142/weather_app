# apps/weather_app/weather_app/tasks.py
import frappe, requests
from datetime import datetime

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"

def _get_settings():
    ws = frappe.get_single("Weather Settings")
    return (ws.api_key or "").strip(), (ws.default_city or "Riyadh").strip()

def _fetch_from_openweather(city, api_key):
    r = requests.get(OPENWEATHER_URL, params={"q": city, "appid": api_key, "units": "metric"}, timeout=10)
    r.raise_for_status()
    j = r.json()
    return j.get("main", {}).get("temp"), j.get("main", {}).get("humidity")

def update_weather():
    api_key, city = _get_settings()

    # ضمن وجود السجل حتى لو مفيش API Key
    if city and not frappe.db.exists("Weather", {"city": city}):
        frappe.get_doc({"doctype": "Weather", "city": city}).insert(ignore_permissions=True)
        frappe.db.commit()

    if not api_key:
        return  # لحد ما المستخدم يحط المفتاح

    try:
        temp, hum = _fetch_from_openweather(city, api_key)
    except Exception:
        return

    name = frappe.db.get_value("Weather", {"city": city}, "name")
    doc = frappe.get_doc("Weather", name) if name else frappe.get_doc({"doctype": "Weather", "city": city})
    doc.temperature = temp
    doc.humidity = hum
    doc.last_updated_on = datetime.now()
    doc.save(ignore_permissions=True)
    frappe.db.commit()

