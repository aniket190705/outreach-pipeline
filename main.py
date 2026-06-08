#!/usr/bin/env python3
"""
main.py — Automated Cold-Outreach Pipeline v2
==============================================
Usage:
    python main.py <seed_domain>
    python main.py stripe.com

New in v2:
    ✦ Deduplication       — removes duplicate contacts/emails
    ✦ AI Personalization  — Claude generates a custom opener per contact
    ✦ CSV Export          — all prospects saved to output/prospects_*.csv
    ✦ Run Report          — summary saved to output/run_report_*.txt
    ✦ Retry + backoff     — failed API calls retried up to 3 times

Stages:
    1. Ocean.io      — find lookalike companies
    2. Prospeo       — decision-makers + verified emails
    3. Claude AI     — personalized email opener per contact
    4. Brevo         — send emails
"""

import sys
import time

from utils import logger
from utils.checkpoint import review_and_confirm
from utils.deduplicator import deduplicate
from utils.reporter import export_csv, write_report
from stages import ocean, prospeo, brevo
from stages.personalizer import personalize_contacts
import config


def validate_domain(domain: str) -> str:
    domain = domain.strip().lower()
    domain = domain.replace("https://", "").replace("http://", "")
    domain = domain.replace("www.", "").rstrip("/")
    if "." not in domain:
        print(f"\n[ERROR] '{domain}' doesn't look like a valid domain (e.g. stripe.com).\n")
        sys.exit(1)
    return domain


def main():
    if len(sys.argv) < 2:
        print("\nUsage:  python main.py <seed_domain>")
        print("Example: python main.py stripe.com\n")
        sys.exit(1)

    seed_domain = validate_domain(sys.argv[1])

    logger.banner()
    print(f"  Seed domain : {seed_domain}")
    print(f"  Started at  : {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Version     : v2 (AI personalization + dedup + CSV export)")
    logger.divider()

    # ── Stage 1: Ocean.io ─────────────────────────────────────────────────────
    lookalike_domains = ocean.get_lookalikes(seed_domain)
    if not lookalike_domains:
        logger.error("No lookalike companies found. Check your Ocean.io API key.")
        sys.exit(1)

    # ── Stage 2: Prospeo ──────────────────────────────────────────────────────
    contacts = prospeo.get_decision_makers(lookalike_domains)
    if not contacts:
        logger.error("No contacts found. Check your Prospeo API key.")
        sys.exit(1)

    # ── Deduplication ─────────────────────────────────────────────────────────
    logger.info("\n  ── ✦ Deduplication ──")
    contacts = deduplicate(contacts)

    # ── Stage 3: AI Personalization ───────────────────────────────────────────
    contacts = personalize_contacts(contacts, sender_name=config.SENDER_NAME)

    # ── CSV Export (all prospects, before filtering) ──────────────────────────
    csv_path = export_csv(contacts, seed_domain)

    # ── Filter to contacts with email ─────────────────────────────────────────
    ready = [c for c in contacts if c.get("email")]
    if not ready:
        logger.error("No verified email addresses found. Check Prospeo credits.")
        sys.exit(1)

    logger.result("Contacts ready to email", len(ready))

    # ── Safety Checkpoint ─────────────────────────────────────────────────────
    confirmed = review_and_confirm(ready)
    if not confirmed:
        sys.exit(0)

    # ── Stage 4: Brevo ────────────────────────────────────────────────────────
    stats = brevo.send_emails(ready)

    # ── Run Report ────────────────────────────────────────────────────────────
    report_path = write_report(seed_domain, lookalike_domains, contacts, ready, stats, csv_path)

    # ── Final Summary ─────────────────────────────────────────────────────────
    logger.divider()
    print(f"""
  ╔══════════════════════════════════════════════════╗
  ║           Pipeline v2 Complete ✔                 ║
  ╠══════════════════════════════════════════════════╣
  ║  Lookalike companies   : {str(len(lookalike_domains)):<24}║
  ║  Contacts found        : {str(len(contacts)):<24}║
  ║  After deduplication   : {str(len(contacts)):<24}║
  ║  Emails ready          : {str(len(ready)):<24}║
  ║  Emails sent           : {str(stats["sent"]):<24}║
  ║  Skipped (no email)    : {str(stats["skipped"]):<24}║
  ║  Failed                : {str(stats["failed"]):<24}║
  ╠══════════════════════════════════════════════════╣
  ║  CSV  → {csv_path:<42}║
  ║  Report → {report_path:<40}║
  ╚══════════════════════════════════════════════════╝
""")


if __name__ == "__main__":
    main()
