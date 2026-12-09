import json
import math
import os
import sqlite3
import time
from google import genai
from google.genai import types

EMERGENCY_KEYWORDS = [
    "chest pain", "heart attack", "cant breathe", "can't breathe",
    "difficulty breathing", "shortness of breath", "severe bleeding",
    "heavy bleeding", "unconscious", "fainted", "fainting", "stroke",
    "paralysis", "seizure", "fits", "poison", "suicidal", "severe burn"
]

LANG_NAMES = {
    "en": "English",
    "hi": "Hindi (Devanagari)",
    "kn": "Kannada (Kannada script)"
}

MODELS_TO_TRY = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]


def haversine_km(lat1, lon1, lat2, lon2):
    if None in (lat1, lon1, lat2, lon2):
        return None
    r = 6371.0
    p1 = math.radians(float(lat1))
    p2 = math.radians(float(lat2))
    dp = math.radians(float(lat2) - float(lat1))
    dl = math.radians(float(lon2) - float(lon1))
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)


def is_emergency(message):
    msg = (message or "").lower()
    return any(k in msg for k in EMERGENCY_KEYWORDS)


def find_hospitals(db_path, message="", user_lat=None, user_lng=None, limit=3):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cols = [row["name"] for row in cur.execute("PRAGMA table_info(hospitals)").fetchall()]
    has_coords = "latitude" in cols and "longitude" in cols
    has_pincode = "pincode" in cols

    select_cols = ["h.id", "h.name", "h.category", "h.address", "h.phone", "d.name AS district_name"]
    if has_pincode:
        select_cols.append("h.pincode")
    if has_coords:
        select_cols.extend(["h.latitude", "h.longitude"])

    rows = cur.execute(
        f"""
        SELECT {", ".join(select_cols)}
        FROM hospitals h
        LEFT JOIN districts d ON h.district_id = d.id
        """
    ).fetchall()
    conn.close()

    msg_lower = (message or "").lower()
    hospitals = []
    for r in rows:
        item = dict(r)
        dist = haversine_km(user_lat, user_lng, item.get("latitude"), item.get("longitude")) if has_coords else None
        item["distance_km"] = dist

        hay = f"{item.get('name', '')} {item.get('address', '')} {item.get('category', '')} {item.get('district_name', '')}".lower()
        keyword_hits = sum(1 for word in msg_lower.split() if len(word) >= 4 and word in hay)
        item["_hits"] = keyword_hits
        hospitals.append(item)

    if any(h["_hits"] > 0 for h in hospitals):
        hospitals.sort(key=lambda x: (-x["_hits"], x["distance_km"] if x["distance_km"] is not None else 999999))
    elif user_lat is not None and user_lng is not None and has_coords:
        hospitals.sort(key=lambda x: x["distance_km"] if x["distance_km"] is not None else 999999)

    for h in hospitals:
        h.pop("_hits", None)

    return hospitals[:limit]


def _local_fallback_reply(emergency, hospitals, message=""):
    msg = (message or "").lower()

    if emergency:
        return (
            "Emergency alert: Please call 108 immediately and go to the nearest District or Teaching Hospital emergency department."
        )

    tips = []
    if any(w in msg for w in ["fever", "temperature", "body pain", "headache"]):
        tips.append("For mild fever or body ache, rest, drink plenty of fluids/ORS, and ask a doctor or pharmacist about common over-the-counter paracetamol if appropriate.")
    if any(w in msg for w in ["cold", "cough", "sore throat", "throat"]):
        tips.append("For mild cold or sore throat, warm fluids, rest, and saline gargles or steam can help; check with a pharmacist or doctor before taking cold medications.")
    if any(w in msg for w in ["acidity", "stomach", "gas", "indigestion", "nausea", "vomit"]):
        tips.append("For mild acidity or stomach upset, eat light meals, stay hydrated with water or ORS, and consult a doctor or pharmacist regarding antacids or ORS.")

    if not tips:
        tips.append("For mild symptoms, rest and stay hydrated; always confirm any medicine or dosage with a doctor or hospital pharmacist.")

    return f"{' '.join(tips)} Check the matching hospital cards below for details and directions."


def generate_bot_reply(db_path, message, user_lat=None, user_lng=None, lang="en"):
    emergency = is_emergency(message)
    hospitals = find_hospitals(db_path, message=message, user_lat=user_lat, user_lng=user_lng, limit=3)
    target_lang = LANG_NAMES.get(lang, "English")

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return {
            "reply": _local_fallback_reply(emergency, hospitals),
            "emergency": emergency,
            "hospitals": hospitals,
        }

    client = genai.Client(api_key=api_key)

    hospital_context = json.dumps(
        [
            {
                "id": h.get("id"),
                "name": h.get("name"),
                "category": h.get("category"),
                "district": h.get("district_name"),
                "address": h.get("address"),
                "phone": h.get("phone"),
                "distance_km": h.get("distance_km"),
            }
            for h in hospitals
        ],
        ensure_ascii=False,
    )

    system_instruction = (
        f"You are HealthBot inside GovHospital Connect for Hassan and Ramanagara districts in Karnataka. "
        f"Respond clearly and concisely in {target_lang}. "
        f"1) Do NOT list, name, or write addresses or phone numbers of hospitals in your text reply—the UI automatically renders interactive hospital cards below your message. Simply refer the user to the hospital cards below. "
        f"2) If the user describes mild symptoms, share general self-care and common over-the-counter (OTC) relief options "
        f"(such as hydration/ORS, paracetamol for mild fever, antacids for acidity) and always advise confirming medicines/dosage with a doctor or hospital pharmacist. "
        f"3) If emergency is true or severe red-flag symptoms appear, immediately urge calling 108 and going to emergency care."
    )
    prompt = (
        f"User message: {message}\n"
        f"Emergency detected: {emergency}\n"
        f"Matching hospitals from database: {hospital_context}"
    )

    reply_text = None
    for model_name in MODELS_TO_TRY:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.4,
                    ),
                )
                candidate = (response.text or "").strip()
                if candidate:
                    reply_text = candidate
                    break
            except Exception as api_err:
                err_str = str(api_err)
                if ("503" in err_str or "UNAVAILABLE" in err_str or "429" in err_str) and attempt == 0:
                    time.sleep(1.0)
                    continue
                break
        if reply_text:
            break

    if not reply_text:
        reply_text = _local_fallback_reply(emergency, hospitals)

    return {"reply": reply_text, "emergency": emergency, "hospitals": hospitals}