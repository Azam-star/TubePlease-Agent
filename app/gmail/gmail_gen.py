import os
import json
import re
import time
import random
import urllib.request
import urllib.error


API_KEY = os.getenv("Gemini_API_Key", "")

# Try the configured model first, then stable fallback models.
MODELS = []
for _model in (
    os.getenv("GEMINI_MODEL", ""),
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-flash-latest",
):
    if _model and _model not in MODELS:
        MODELS.append(_model)


def _ask_model(model, prompt, timeout):
    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{model}:generateContent"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 800
        }
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": API_KEY
        },
        method="POST"
    )

    with urllib.request.urlopen(req, timeout=timeout) as response:
        data = json.loads(response.read().decode())

    return data["candidates"][0]["content"]["parts"][0]["text"]


def generate_email_with_gemini(command):
    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing.")

    prompt = f"""
You are a professional Gmail email writing assistant.

Convert the user's voice command into a professional email.

Rules:
- The email must be about the exact topic, purpose and recipient in the user's command.
- Follow every detail in the command (occasion, relationship, tone, request).
- Never replace the requested topic with a generic email such as "catching up".
- If a detail is missing, leave a clear placeholder like [Date] or [Location].
- Do not copy the command literally.
- Do not explain anything.
- Do not invent names, dates, prices, companies, attachments, or facts.
- Keep the email natural and concise.
- Include an appropriate greeting and closing.

Output exactly:

SUBJECT: <subject>
BODY:
<email body>

User command:
{command}
"""

    # Stay under gunicorn's 30 second worker timeout.
    deadline = time.monotonic() + 24
    transient_codes = (429, 500, 502, 503, 504)
    last_error = "Unknown error"
    attempt = 0

    while time.monotonic() < deadline and attempt < 6:
        model = MODELS[attempt % len(MODELS)]
        attempt += 1
        remaining = deadline - time.monotonic()

        try:
            text = _ask_model(model, prompt, min(8, remaining))
            text = re.sub(r"```(?:text)?|```", "", text).strip()

            subject = re.search(r"SUBJECT:\s*(.+)", text, re.I)
            body = re.search(r"BODY:\s*([\s\S]+)", text, re.I)

            if not subject or not body:
                last_error = "invalid email format from " + model
                continue

            return {
                "subject": subject.group(1).strip(),
                "body": body.group(1).strip()
            }

        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode()
            except Exception:
                detail = str(e)
            try:
                detail = json.loads(detail)["error"]["message"]
            except Exception:
                pass
            last_error = f"HTTP {e.code} from {model}: {detail[:160]}"

            if e.code == 400 or e.code == 404:
                # Unknown or unsupported model: go to the next model.
                continue
            if e.code not in transient_codes:
                raise RuntimeError(f"Gemini API error: {detail}")

            wait = min(1.0 + random.random(), max(0, deadline - time.monotonic()))
            if wait > 0:
                time.sleep(wait)

        except Exception as e:
            last_error = f"{type(e).__name__}: {e} from {model}"
            wait = min(1.0, max(0, deadline - time.monotonic()))
            if wait > 0:
                time.sleep(wait)

    raise RuntimeError(
        "Gemini is busy right now (" + last_error + "). Please try again in a moment."
    )
