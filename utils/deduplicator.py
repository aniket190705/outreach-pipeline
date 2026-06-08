"""
utils/deduplicator.py — Deduplication of contacts.
Removes duplicate contacts by email address and by name+company combo.
Also normalises email addresses to lowercase.
"""

from utils import logger


def deduplicate(contacts: list[dict]) -> list[dict]:
    """
    Remove duplicate contacts from the list.
    Priority rules:
      1. Deduplicate by email (keep first occurrence)
      2. Deduplicate by (name, domain) pair — same person, different source
      3. Keep contacts without an email (they may still be useful)
    Returns the cleaned list and logs how many were removed.
    """
    seen_emails  = set()
    seen_persons = set()
    unique       = []
    dupes        = 0

    for contact in contacts:
        email  = (contact.get("email") or "").strip().lower()
        name   = (contact.get("name")  or "").strip().lower()
        domain = (contact.get("domain") or "").strip().lower()

        person_key = f"{name}::{domain}"

        if email and email in seen_emails:
            logger.warn(f"  Duplicate email skipped: {email}")
            dupes += 1
            continue

        if person_key and person_key in seen_persons:
            logger.warn(f"  Duplicate person skipped: {name} @ {domain}")
            dupes += 1
            continue

        if email:
            seen_emails.add(email)
            contact["email"] = email  # normalise to lowercase

        if person_key:
            seen_persons.add(person_key)

        unique.append(contact)

    logger.success(f"Deduplication: {len(contacts)} → {len(unique)} contacts ({dupes} duplicate(s) removed)")
    return unique
