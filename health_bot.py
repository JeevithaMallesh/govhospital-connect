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

DISTRICT_ALIASES = {
    "hassan": "Hassan",
    "हासन": "Hassan",
    "ಹಾಸನ": "Hassan",
    "ramanagara": "Ramanagara",
    "रामनगर": "Ramanagara",
    "ರಾಮನಗರ": "Ramanagara",
}

TALUKS_LIST = [
    "hassan", "alur", "arkalgud", "arsikere", "belur",
    "channarayapatna", "holenarasipura", "sakaleshpura",
    "ramanagara", "channapatna", "kanakapura", "magadi", "harohalli"
]


def is_emergency(message):
    msg = (message or "").lower()
    return any(k in msg for k in EMERGENCY_KEYWORDS)


def _distance_km(lat1, lng1, lat2, lng2):
    if None in (lat1, lng1, lat2, lng2):
        return float("inf")
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _find_matching_hospitals(db_path, message, user_lat=None, user_lng=None, limit=3):
    if not db_path or not os.path.exists(db_path):
        return []

    msg = (message or "").lower()
    matched_district = None
    for alias, canon in DISTRICT_ALIASES.items():
        if alias in msg:
            matched_district = canon
            break

    matched_taluk = next((t for t in TALUKS_LIST if t in msg), None)

    is_maternal = any(w in msg for w in ["pregnan", "maternity", "delivery", "child", "baby", "antenatal"])
    is_urgent_specialist = is_emergency(message) or any(
        w in msg for w in ["high fever", "severe", "specialist", "surgery", "scan", "xray", "x-ray", "fracture"]
    )

    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        # Detect table & district column dynamically to stay compatible with your schema
        tables = [r["name"] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
        if "hospitals" not in tables:
            conn.close()
            return []

        cols = [r["name"] for r in cur.execute("PRAGMA table_info(hospitals)").fetchall()]
        has_districts_table = "districts" in tables

        if has_districts_table and "district_id" in cols:
            rows = cur.execute(
                """
                SELECT h.id, h.name, h.category, h.address, h.phone,
                       h.latitude, h.longitude, d.name AS district_name
                FROM hospitals h
                LEFT JOIN districts d ON h.district_id = d.id
                """
            ).fetchall()
        else:
            dist_col = "district_name" if "district_name" in cols else ("district" if "district" in cols else "NULL")
            rows = cur.execute(
                f"""
                SELECT id, name, category, address, phone,
                       latitude, longitude, {dist_col} AS district_name
                FROM hospitals
                """
            ).fetchall()
        conn.close()
    except Exception:
        return []

    scored = []
    for r in rows:
        item = dict(r)
        name_l = (item.get("name") or "").lower()
        cat_l = (item.get("category") or "").lower()
        addr_l = (item.get("address") or "").lower()
        dist_l = (item.get("district_name") or "").lower()

        score = 0
        if matched_district:
            if dist_l == matched_district.lower():
                score += 10
            else:
                score -= 5

        if matched_taluk and (matched_taluk in name_l or matched_taluk in addr_l):
            score += 8

        if is_maternal and any(k in cat_l or k in name_l for k in ["mother", "child", "maternity"]):
            score += 7

        if is_urgent_specialist and any(
            k in cat_l or k in name_l for k in ["teaching", "district", "general", "taluk"]
        ):
            score += 5
        elif not is_urgent_specialist and any(k in cat_l for k in ["primary", "community", "taluk"]):
            score += 3

        if user_lat is not None and user_lng is not None and item.get("latitude") and item.get("longitude"):
            dist_km = _distance_km(float(user_lat), float(user_lng), float(item["latitude"]), float(item["longitude"]))
            item["distance_km"] = round(dist_km, 1)
            score += max(0.0, 6.0 - min(dist_km, 60.0) / 10.0)
        else:
            item["distance_km"] = None

        scored.append((score, item))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[:limit]]


def _local_fallback_reply(emergency, message="", hospitals=None):
    msg = (message or "").lower()

    if emergency:
        base = "Emergency alert: Call 108 immediately and go to the nearest emergency hospital right away."
    else:
        tips = []
        if any(w in msg for w in ["fever", "temperature", "body pain", "headache"]):
            tips.append(
                "For mild fever or body ache, rest, drink plenty of fluids or ORS, and ask a doctor or pharmacist about common over-the-counter paracetamol if appropriate."
            )
        if any(w in msg for w in ["cold", "cough", "sore throat", "throat"]):
            tips.append(
                "For mild cold, cough, or sore throat, stay hydrated with warm fluids, rest, and try warm salt-water gargles or steam; check with a doctor or pharmacist before taking cold medicine."
            )
        if any(w in msg for w in ["acidity", "stomach", "gas", "indigestion", "nausea", "vomit"]):
            tips.append(
                "For mild acidity or stomach discomfort, eat light meals, sip water or ORS, and consult a doctor or pharmacist regarding antacids or ORS."
            )
        if not tips:
            tips.append(
                "For general symptom care, rest, stay hydrated, monitor how you feel, and consult a qualified doctor or pharmacist for safe medicine and dosage guidance."
            )
        base = " ".join(tips)

    if hospitals:
        names = ", ".join(h["name"] for h in hospitals if h.get("name"))
        if names:
            base += f" Suggested government facilities to consider visiting: {names}."
    return base


def generate_bot_reply(db_path, message, user_lat=None, user_lng=None, lang="en"):
    emergency = is_emergency(message)
    target_lang = LANG_NAMES.get(lang, "English")
    hospitals = _find_matching_hospitals(db_path, message, user_lat=user_lat, user_lng=user_lng, limit=3)

    hospital_summary = "\n".join(
        f"- {h.get('name')} ({h.get('category') or 'Government Hospital'}, {h.get('district_name') or 'Karnataka'}): {h.get('address') or ''} | Phone: {h.get('phone') or 'N/A'}"
        for h in hospitals
    ) or "No specific facilities matched."

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return {
            "reply": _local_fallback_reply(emergency, message, hospitals),
            "emergency": emergency,
            "hospitals": hospitals,
        }

    client = genai.Client(api_key=api_key)

    system_instruction = (
        f"You are HealthBot, an AI medical and healthcare guidance assistant inside GovHospital Connect. "
        f"Respond clearly, empathetically, and concisely in {target_lang}. "
        f"1) Stay focused on medical, health, wellness, and symptom self-care questions. "
        f"If the user asks something unrelated to health or medicine, politely state that you only help with health and medical questions. "
        f"2) When the user shares symptoms, provide practical care and general over-the-counter (OTC) comfort guidance "
        f"(such as hydration/ORS, rest, fever/cold/acidity care) and always advise confirming any medicine or dosage with a doctor or pharmacist. "
        f"3) Also suggest relevant government hospital(s) from the provided list that fit their symptoms/location so they know where to seek in-person care. "
        f"4) If emergency is true or severe red-flag symptoms appear, immediately urge calling 108 and getting urgent emergency care."
    )

    prompt = (
        f"User message: {message}\n"
        f"Emergency detected: {emergency}\n"
        f"Matching government hospitals from database:\n{hospital_summary}"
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
        reply_text = _local_fallback_reply(emergency, message, hospitals)

    return {"reply": reply_text, "emergency": emergency, "hospitals": hospitals}