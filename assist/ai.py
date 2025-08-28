import re
from datetime import datetime

def summarize_text(text: str) -> str:
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return " ".join(sentences[:3]) if len(sentences) > 3 else text


def simplify_text(text: str) -> str:
    replacements = {
        "utilise": "use",
        "commence": "start",
        "terminate": "end",
        "assistance": "help",
        "eligibility": "who can apply",
        "chronic": "long-lasting",
    }
    for k, v in replacements.items():
        text = re.sub(k, v, text, flags=re.I)
    return text


def form_assistant(field: str, value: str):
    hints = {
        "full_name": "Use your full legal name.",
        "dob": "Date of birth must be DD/MM/YYYY.",
        "postcode": "Enter a valid UK postcode (e.g., SW1A 1AA).",
        "licence_no": "Licence number should be 16 characters.",
        "email": "Use a valid personal email address.",
    }
    resp = {"tip": hints.get(field, "Provide accurate info.")}
    v = (value or "").strip()

    if field == "dob":
        if not re.match(r'^\d{2}/\d{2}/\d{4}$', v):
            resp["error"] = "Invalid date format."
        else:
            try:
                d = datetime.strptime(v, "%d/%m/%Y").date()
                age = (datetime.today().date() - d).days // 365
                if age < 17:
                    resp["error"] = "You must be 17+."
            except:
                resp["error"] = "Not a valid date."

    if field == "licence_no" and v and len(v) != 16:
        resp["error"] = "Licence number must be 16 chars."

    if field == "postcode" and v and not re.match(r'^[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}$', v.upper()):
        resp["error"] = "Enter valid UK postcode."

    return resp

def navigation_ai(query: str):
    q = (query or "").lower()
    routes = {
        "renew licence": "/forms/driving-licence/renew/",
        "driving licence": "/forms/driving-licence/renew/",
        "diabetes": "/info/diabetes/",
        "home": "/",
    }
    for k, v in routes.items():
        if k in q:
            return {"intent": k, "target_url": v}
    return {"intent": "unknown", "target_url": "/"}
