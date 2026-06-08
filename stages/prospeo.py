import time
import requests
from utils import logger
import config


PROSPEO_BASE = "https://api.prospeo.io"


TARGET_SENIORITIES = ["Founder/Owner", "C-Suite", "Vice President", "Director", "Head"]


def _headers():
    return {
        "X-KEY": config.PROSPEO_API_KEY,
        "Content-Type": "application/json",
    }


def get_decision_makers(domains: list[str]) -> list[dict]:
 
    logger.stage(2, "Prospeo — Finding decision-makers + emails")
    logger.info(f"Domains to process : {len(domains)}")

    all_contacts = []

    for i, domain in enumerate(domains, 1):
        logger.info(f"[{i}/{len(domains)}] Searching {domain} ...")
        persons = _search_persons(domain)

        if not persons:
            logger.warn(f"  {domain} → No contacts found")
            time.sleep(config.RATE_LIMIT_DELAY)
            continue

        logger.info(f"  {domain} → {len(persons)} person(s) found, enriching emails...")

        for person in persons[:config.MAX_CONTACTS_PER_COMPANY]:
            contact = _enrich_person(person, domain)
            if contact:
                all_contacts.append(contact)
            time.sleep(config.RATE_LIMIT_DELAY)

    with_email = [c for c in all_contacts if c.get("email")]
    logger.success(f"Total contacts: {len(all_contacts)} ({len(with_email)} with verified email)")
    return all_contacts


def _search_persons(domain: str) -> list[dict]:

    payload = {
        "page": 1,
        "filters": {
            "company": {
                "websites": {
                    "include": [domain]
                }
            },
            "person_seniority": {
                "include": TARGET_SENIORITIES
            }
        }
    }

    try:
        resp = requests.post(
            f"{PROSPEO_BASE}/search-person",
            headers=_headers(),
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
    except requests.exceptions.HTTPError:
        body = {}
        try:
            body = resp.json()
        except Exception:
            pass
        error_code = body.get("error_code", "")
        if error_code == "NO_RESULTS":
            return []
        logger.warn(f"  Prospeo search HTTP {resp.status_code} for {domain}: {error_code} — {body.get('filter_error', '')}")
        return []
    except requests.exceptions.RequestException as e:
        logger.error(f"  Network error searching {domain}: {e}")
        return []

    data = resp.json()
    if data.get("error"):
        error_code = data.get("error_code", "")
        if error_code != "NO_RESULTS":
            logger.warn(f"  Prospeo error for {domain}: {error_code}")
        return []

    return [r.get("person", {}) for r in data.get("results", []) if r.get("person")]


def _enrich_person(person: dict, domain: str) -> dict | None:
    person_id  = person.get("person_id")
    full_name  = person.get("full_name", "")
    first_name = person.get("first_name") or (full_name.split()[0] if full_name else "there")
    title      = person.get("current_job_title", "Executive")
    linkedin   = person.get("linkedin_url", "")

    if not person_id:
        return None

    payload = {
        "only_verified_email": True,
        "data": {
            "person_id": person_id
        }
    }

    try:
        resp = requests.post(
            f"{PROSPEO_BASE}/enrich-person",
            headers=_headers(),
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
    except requests.exceptions.HTTPError:
        body = {}
        try:
            body = resp.json()
        except Exception:
            pass
        error_code = body.get("error_code", "")
        if error_code == "NO_MATCH":
            logger.warn(f"    {full_name} — no verified email found")
        elif error_code == "INSUFFICIENT_CREDITS":
            logger.error("    Prospeo: out of credits!")
        else:
            logger.warn(f"    {full_name} — enrich HTTP {resp.status_code}: {error_code}")
        return None
    except requests.exceptions.RequestException as e:
        logger.error(f"    Network error enriching {full_name}: {e}")
        return None

    data = resp.json()
    if data.get("error"):
        logger.warn(f"    {full_name} — {data.get('error_code', 'unknown error')}")
        return None

    email_obj = data.get("person", {}).get("email", {})
    email = email_obj.get("email", "") if isinstance(email_obj, dict) else ""

    if not email:
        logger.warn(f"    {full_name} — email not revealed")
        return None

    logger.success(f"    ✔ {full_name} ({title}) — {email}")

    return {
        "company": domain,
        "domain": domain,
        "name": full_name,
        "first_name": first_name,
        "title": title,
        "linkedin_url": linkedin,
        "email": email.strip().lower(),
    }
