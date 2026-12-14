import os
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


def is_emergency(message):
    msg = (message or "").lower()
    return any(k in msg for k in EMERGENCY_KEYWORDS)


def _local_fallback_reply(emergency, message=""):
    msg = (message or "").lower()

    if emergency:
        return (
            "Emergency alert: Call 108 immediately and get urgent emergency medical care right away."
        )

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

    return " ".join(tips)


def generate_bot_reply(db_path, message, user_lat=None, user_lng=None, lang="en"):
    emergency = is_emergency(message)
    target_lang = LANG_NAMES.get(lang, "English")

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return {
            "reply": _local_fallback_reply(emergency, message),
            "emergency": emergency,
            "hospitals": [],
        }

    client = genai.Client(api_key=api_key)

    system_instruction = (
        f"You are HealthBot, an AI medical and healthcare guidance assistant inside GovHospital Connect. "
        f"Respond clearly, empathetically, and concisely in {target_lang}. "
        f"1) Stay strictly focused on medical, health, wellness, and symptom self-care questions. "
        f"If the user asks something unrelated to health or medicine, politely state that you only help with health and medical questions. "
        f"2) When the user shares symptoms, provide practical care and general over-the-counter (OTC) comfort guidance "
        f"(such as hydration/ORS, rest, fever/cold/acidity care) and always advise confirming any medicine or dosage with a doctor or pharmacist. "
        f"3) Do NOT recommend, list, or name specific hospitals or clinics. "
        f"4) If emergency is true or severe red-flag symptoms appear, immediately urge calling 108 and getting urgent emergency care."
    )

    prompt = (
        f"User message: {message}\n"
        f"Emergency detected: {emergency}"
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
        reply_text = _local_fallback_reply(emergency, message)

    return {"reply": reply_text, "emergency": emergency, "hospitals": []}