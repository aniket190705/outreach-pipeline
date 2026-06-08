"""
utils/reporter.py — CSV export and run summary report.
After each pipeline run, writes:
  - prospects.csv : all discovered contacts with full details
  - run_report.txt: human-readable summary of the run
"""

import csv
import os
from datetime import datetime
from utils import logger


OUTPUT_DIR = "output"


def _ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def export_csv(contacts: list[dict], seed_domain: str) -> str:
    """
    Write all contacts to a timestamped CSV file.
    Returns the file path.
    """
    _ensure_output_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename  = f"{OUTPUT_DIR}/prospects_{seed_domain.replace('.', '_')}_{timestamp}.csv"

    fieldnames = ["name", "title", "email", "company", "domain", "linkedin_url", "personalized_intro"]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore", quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(contacts)

    logger.success(f"CSV exported → {filename}  ({len(contacts)} rows)")
    return filename


def write_report(
    seed_domain:  str,
    lookalikes:   list[str],
    contacts:     list[dict],
    ready:        list[dict],
    send_stats:   dict,
    csv_path:     str,
) -> str:
    """
    Write a human-readable run report.
    Returns the file path.
    """
    _ensure_output_dir()
    timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = f"{OUTPUT_DIR}/run_report_{timestamp}.txt"

    with_email    = [c for c in contacts if c.get("email")]
    without_email = [c for c in contacts if not c.get("email")]

    lines = [
        "═" * 56,
        "  OUTREACH PIPELINE — RUN REPORT",
        f"  Generated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "═" * 56,
        "",
        "STAGE 1 — OCEAN.IO",
        f"  Seed domain          : {seed_domain}",
        f"  Lookalike companies  : {len(lookalikes)}",
        "",
        "  Companies found:",
        *[f"    • {d}" for d in lookalikes],
        "",
        "STAGE 2 — PROSPEO",
        f"  Total contacts found : {len(contacts)}",
        f"  With verified email  : {len(with_email)}",
        f"  Without email        : {len(without_email)}",
        "",
        "DEDUPLICATION",
        f"  Contacts after dedup : {len(ready)}",
        "",
        "STAGE 3 — BREVO",
        f"  Emails sent          : {send_stats.get('sent', 0)}",
        f"  Skipped (no email)   : {send_stats.get('skipped', 0)}",
        f"  Failed               : {send_stats.get('failed', 0)}",
        "",
        "OUTPUT",
        f"  CSV file             : {csv_path}",
        f"  This report          : {report_path}",
        "",
        "═" * 56,
        "",
        "CONTACTS EMAILED:",
        f"  {'Name':<22} {'Title':<22} {'Email':<30} {'Company'}",
        f"  {'─'*22} {'─'*22} {'─'*30} {'─'*20}",
        *[
            f"  {(c.get('name') or '')[:21]:<22} "
            f"{(c.get('title') or '')[:21]:<22} "
            f"{(c.get('email') or '')[:29]:<30} "
            f"{(c.get('company') or '')[:19]}"
            for c in ready if c.get("email")
        ],
        "",
        "═" * 56,
    ]

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.success(f"Run report saved → {report_path}")
    return report_path