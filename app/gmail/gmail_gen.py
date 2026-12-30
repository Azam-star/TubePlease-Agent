import os
import json
import re
import time
import random
import urllib.request
import urllib.error

API_KEY = os.getenv("Gemini_API_Key", "")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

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

    url = (
        f"https://generativelanguage.googleapis.com/"
        f"v1beta/models/{MODEL}:generateContent"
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

    # Stay under gunicorn's 30 second worker timeout.
    deadline = time.monotonic() + 22
    transient_codes = (429, 500, 502, 503, 504)
    last_error = "Unknown error"

    for attempt in range(5):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break

        try:
            with urllib.request.urlopen(
                req, timeout=min(15, remaining)
            ) as response:
                data = json.loads(response.read().decode())

            text = data["candidates"][0]["content"]["parts"][0]["text"]
            text = re.sub(r"```(?:text)?|```", "", text).strip()

            subject = re.search(r"SUBJECT:\s*(.+)", text, re.I)
            body = re.search(r"BODY:\s*([\s\S]+)", text, re.I)

            if not subject or not body:
                raise RuntimeError("Gemini returned an invalid email format.")

            return {
                "subject": subject.group(1).strip(),
                "body": body.group(1).strip()
            }

        except urllib.error.HTTPError as e:
            last_error = f"HTTP {e.code}"
            if e.code not in transient_codes:
                try:
                    detail = e.read().decode()
                except Exception:
                    detail = str(e)
                raise RuntimeError(f"Gemini API error: {detail}")

            wait = min((2 ** attempt) + random.random(), max(0, deadline - time.monotonic()))
            if wait > 0:
                time.sleep(wait)

        except Exception as e:
            # Keep format errors final; retry network and timeout errors.
            if isinstance(e, RuntimeError):
                raise
            last_error = str(e)
            wait = min(1.5, max(0, deadline - time.monotonic()))
            if wait > 0:
                time.sleep(wait)

    raise RuntimeError(
        "Gemini is busy right now (" + last_error + "). Please try again in a moment."
    )
