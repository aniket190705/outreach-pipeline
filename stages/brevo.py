import time
import requests
from utils import logger
import config


BREVO_BASE_URL = "https://api.brevo.com/v3"


EMAIL_SUBJECT = "Quick idea for {company}"

# With AI personalization
EMAIL_BODY_HTML_PERSONALIZED = """\
<html>
<body style="font-family: Georgia, serif; font-size: 16px; color: #1a1a1a;
             max-width: 560px; margin: 0 auto; padding: 32px 16px; line-height: 1.7;">

  <p>Hi {first_name},</p>

  <p>{personalized_intro}</p>

  <p>
    We help growth-stage B2B companies build and automate their outbound
    motion — from identifying the right accounts to landing in the right
    inbox at the right time — without adding headcount.
  </p>

  <p>
    Given your role as <em>{title}</em>, I thought this might be worth a
    quick conversation. Would a 15-minute call this week or next work?
  </p>

  <p style="margin-top: 32px;">
    Best,<br>
    <strong>{sender_name}</strong><br>
    <a href="mailto:{sender_email}" style="color: #1a1a1a;">{sender_email}</a>
  </p>

  <p style="font-size: 12px; color: #888; margin-top: 40px; border-top: 1px solid #eee; padding-top: 16px;">
    If this isn't the right fit, just reply and I'll make sure you're not contacted again.
  </p>

</body>
</html>
"""

# Default.
EMAIL_BODY_HTML_DEFAULT = """\
<html>
<body style="font-family: Georgia, serif; font-size: 16px; color: #1a1a1a;
             max-width: 560px; margin: 0 auto; padding: 32px 16px; line-height: 1.7;">

  <p>Hi {first_name},</p>

  <p>
    I came across <strong>{company}</strong> while researching companies doing
    interesting work in your space, and wanted to reach out directly.
  </p>

  <p>
    We help growth-stage B2B companies build and automate their outbound
    motion — from identifying the right accounts to landing in the right
    inbox at the right time — without adding headcount.
  </p>

  <p>
    Given your role as <em>{title}</em>, I thought this might be worth a
    quick conversation. Would a 15-minute call this week or next work?
  </p>

  <p style="margin-top: 32px;">
    Best,<br>
    <strong>{sender_name}</strong><br>
    <a href="mailto:{sender_email}" style="color: #1a1a1a;">{sender_email}</a>
  </p>

  <p style="font-size: 12px; color: #888; margin-top: 40px; border-top: 1px solid #eee; padding-top: 16px;">
    If this isn't the right fit, just reply and I'll make sure you're not contacted again.
  </p>

</body>
</html>
"""


def send_emails(contacts: list[dict]) -> dict:

    logger.stage(4, "Brevo — Sending personalized outreach emails")

    stats = {"sent": 0, "skipped": 0, "failed": 0}
    ai_count = sum(1 for c in contacts if c.get("personalized_intro"))
    logger.info(f"AI-personalized: {ai_count}/{len(contacts)} contacts")

    for i, contact in enumerate(contacts, 1):
        email   = contact.get("email", "").strip()
        name    = contact.get("name", "there")
        company = contact.get("company") or contact.get("domain", "your company")
        title   = contact.get("title", "Executive")
        first   = contact.get("first_name") or name.split()[0]
        intro   = contact.get("personalized_intro", "")

        if not email:
            logger.warn(f"[{i}] Skipping {name} — no email address")
            stats["skipped"] += 1
            continue

        mode = "AI ✨" if intro else "default"
        logger.info(f"[{i}/{len(contacts)}] Sending to {name} <{email}> [{mode}]...")

        ok = _send_single(
            to_email=email,
            to_name=name,
            first_name=first,
            title=title,
            company=company,
            personalized_intro=intro,
        )

        if ok:
            logger.success(f"  Sent → {email}")
            stats["sent"] += 1
        else:
            logger.error(f"  Failed → {email}")
            stats["failed"] += 1

        time.sleep(config.RATE_LIMIT_DELAY)

    logger.divider()
    logger.result("Sent",    stats["sent"])
    logger.result("Skipped", stats["skipped"])
    logger.result("Failed",  stats["failed"])

    return stats


def _send_single(
    to_email: str,
    to_name: str,
    first_name: str,
    title: str,
    company: str,
    personalized_intro: str = "",
) -> bool:
    tokens = {
        "first_name":         first_name,
        "title":              title,
        "company":            company,
        "personalized_intro": personalized_intro,
        "sender_name":        config.SENDER_NAME,
        "sender_email":       config.SENDER_EMAIL,
    }

    subject = EMAIL_SUBJECT.format(**tokens)

    if personalized_intro:
        html_body = EMAIL_BODY_HTML_PERSONALIZED.format(**tokens)
    else:
        html_body = EMAIL_BODY_HTML_DEFAULT.format(**tokens)

    payload = {
        "sender": {"name": config.SENDER_NAME, "email": config.SENDER_EMAIL},
        "to": [{"email": to_email, "name": to_name}],
        "subject": subject,
        "htmlContent": html_body,
    }

    headers = {
        "api-key": config.BREVO_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    try:
        resp = requests.post(
            f"{BREVO_BASE_URL}/smtp/email",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        return True
    except requests.exceptions.HTTPError:
        code = resp.status_code
        if code == 401:
            logger.error("Brevo: Invalid API key.")
        elif code == 400:
            logger.error(f"Brevo: Bad request — {resp.text[:300]}")
        elif code == 429:
            logger.warn("Brevo: Rate limited. Sleeping 15s...")
            time.sleep(15)
        else:
            logger.error(f"Brevo: HTTP {code} — {resp.text[:200]}")
        return False
    except requests.exceptions.RequestException as e:
        logger.error(f"  Network error: {e}")
        return False
