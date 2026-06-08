"""
stages/personalizer.py — AI-powered email personalization using Gemini 2.5 Flash.
For each contact, Gemini generates a custom opening line based on:
  - Their name and title
  - Their company domain
  - The sender's context

Uses gemini-2.5-flash for speed and generous free tier.
"""

import time
import requests
from utils import logger
import config
import csv
from pathlib import Path

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"


def personalize_contacts(contacts: list[dict], sender_name: str) -> list[dict]:
    
    logger.stage(3, "Gemini AI — Generating personalized email openers")
    logger.info(f"Personalizing {len([c for c in contacts if c.get('email')])} contacts...")

    for i, contact in enumerate(contacts, 1):
        if not contact.get("email"):
            contact["personalized_intro"] = ""
            continue

        name    = contact.get("name", "there")
        title   = contact.get("title", "Executive")
        company = contact.get("company") or contact.get("domain", "your company")

        logger.info(f"[{i}] Personalizing for {name} @ {company}...")

        intro = _generate_intro(name, title, company, sender_name)
        contact["personalized_intro"] = intro

        if intro:
            logger.success(f"  ✔ {intro[:80]}...")
        else:
            logger.warn(f"  Falling back to default intro for {name}")

        time.sleep(0.5)

    return contacts


def _generate_intro(name: str, title: str, company: str, sender_name: str) -> str:

    prompt = f"""You are writing a cold outreach email opener. Generate ONE single sentence 
that serves as a personalized opening line for an email to this person:

- Name: {name}
- Title: {title}
- Company: {company}

The opening line should:
- Be natural and conversational, not salesy
- Reference something specific and credible about their role or company
- Be 1 sentence only (20-35 words)
- NOT start with "I" — start with something about them or their company
- NOT use generic phrases like "I hope this finds you well"

Reply with ONLY the opening sentence, nothing else."""

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ],
        "generationConfig": {
            "maxOutputTokens": 100,
            "temperature": 0.8,
        }
    }

    try:
        resp = requests.post(
            GEMINI_URL,
            params={"key": config.GEMINI_API_KEY},
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
   
        # Extract text from Gemini response structure
        text = (
            data.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "")
            .strip()
        )
        # Collapse newlines and extra whitespace — Gemini sometimes adds them
        text = " ".join(text.split())
        # Clean up any quotes the model might add
        text = text.strip('"').strip("'").strip()
        return text

    except requests.exceptions.HTTPError:
        code = resp.status_code
        if code == 401 or code == 403:
            logger.error("Gemini API: Invalid API key. Check GEMINI_API_KEY in .env.")
        elif code == 429:
            logger.warn("Gemini API: Rate limited — using default intro for this contact.")
        else:
            logger.warn(f"Gemini API: HTTP {code} — {resp.text[:150]}")
        return ""
    except Exception as e:
        logger.warn(f"Gemini API error: {e}")
        return ""
    
    