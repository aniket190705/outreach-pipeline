import os
import requests
from dotenv import load_dotenv

load_dotenv()

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"
API_KEY = os.getenv("GEMINI_API_KEY")

payload = {
    "contents": [{"parts": [{"text": "Say hello in one sentence."}]}],
    "generationConfig": {"maxOutputTokens": 50}
}

try:
    resp = requests.post(
        GEMINI_URL,
        params={"key": API_KEY},
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=20,
    )
    resp.raise_for_status()
    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    print(f"✔ Gemini is working!\nResponse: {text}")
except Exception as e:
    print(f"✖ Gemini failed: {e}")
    if hasattr(e, 'response') and e.response is not None:
        print(e.response.text)