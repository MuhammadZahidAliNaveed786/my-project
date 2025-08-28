from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from . import ai
import re
from transformers import pipeline

# ------------------ PAGE VIEWS ------------------

def home(request):
    """Homepage with navigation links"""
    return render(request, "assist/home.html")

def form_driving_licence(request):
    """Driving Licence Renewal Form"""
    if request.method == "POST":
        # Normally save or validate form data here
        pass
    return render(request, "assist/form_driving_licence.html")

def info_transport_policy(request):
    """Policy info page with AI summarizer"""
    return render(request, "assist/info_transport_policy.html")

# ------------------ API ENDPOINTS ------------------
summarizer = pipeline("summarization", model="t5-small")
@csrf_exempt
def api_summarize(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            text = data.get("text", "")

            if not text.strip():
                return JsonResponse({"error": "No text provided"}, status=400)

            summary = summarizer(
                text,
                max_length=120,
                min_length=40,
                do_sample=True,
                temperature=0.9,  
                top_p=0.95
            )[0]['summary_text']

            return JsonResponse({"summary": summary})

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request"}, status=400)
@csrf_exempt
def api_form_assist(request):
    data = json.loads(request.body)
    field = data.get("field", "").lower().strip()
    value = data.get("value", "").strip()

   
    field_aliases = {
       
        "email": "email", "mail": "email",
        "postcode": "postcode", "zip": "postcode", "zipcode": "postcode",
        "licence_no": "licence", "licence": "licence", "license": "licence"
    }
    field = field_aliases.get(field, field)

    response = {"status": "ok", "message": "Looks good!"}

    if field == "dob":
        if not re.match(r"^\d{2}/\d{2}/\d{4}$", value):
            response = {
                "status": "error",
                "message": "Date of birth must be in DD/MM/YYYY format. Example: 12/05/1985."
            }

    elif field == "email":
        if not re.match(r"^[^@]+@[^@]+\.[^@]+$", value):
            response = {
                "status": "error",
                "message": "Invalid email. Example: example@email.com."
            }

    elif field == "postcode":
        if not re.match(r"^[A-Z]{1,2}[0-9][A-Z0-9]? ?[0-9][A-Z]{2}$", value, re.I):
            response = {
                "status": "error",
                "message": "Postcode should look like SW1A 1AA."
            }

    elif field == "licence":
        if not re.match(r"^[A-Z0-9]{6,16}$", value, re.I):
            response = {
                "status": "error",
                "message": "Licence number must be 6–16 characters, only letters and numbers."
            }

    else:
        response = {
            "status": "error",
            "message": f"I don’t recognize the field '{field}'. Try: dob, email, postcode, licence."
        }

    return JsonResponse(response)

@csrf_exempt
def api_navigate(request):
    import json
    data = json.loads(request.body)
    query = data.get("query", "").lower()

    # Navigation intents
    if "home" in query or "homepage" in query or "start" in query:
        return JsonResponse({
            "type": "nav",
            "redirect": "/",
            "answer": "Here’s the homepage where you can access all services."
        })
    if "licence" in query or "license" in query:
        return JsonResponse({
            "type": "nav",
            "redirect": "/forms/driving-licence/renew/",
            "answer": "You can renew your driving licence here."
        })
    if "transport" in query or "policy" in query:
        return JsonResponse({
            "type": "nav",
            "redirect": "/info/transport-policy/",
            "answer": "Here’s the government transport policy page."
        })

    # Fallback
    return JsonResponse({
        "type": "chat",
        "answer": "I can help with licence renewals, transport policy, or take you back to the homepage."
    })
