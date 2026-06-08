"""
utils/checkpoint.py — Safety checkpoint before emails are sent.
Shows a summary table and waits for explicit user confirmation.
"""

from utils import logger


def review_and_confirm(contacts: list[dict]) -> bool:
    """
    Display a summary of all contacts about to be emailed.
    Returns True if the user confirms, False to abort.

    Each contact dict should have:
        company, name, title, email
    """
    logger.divider()
    print(f"\n  {'⚡'} {'SAFETY CHECKPOINT':^52} {'⚡'}")
    logger.divider()
    print(f"\n  {'#':<4} {'Name':<22} {'Title':<20} {'Email':<30} {'Company'}")
    print(f"  {'─'*4} {'─'*22} {'─'*20} {'─'*30} {'─'*20}")

    for i, c in enumerate(contacts, 1):
        name    = (c.get("name")    or "—")[:21]
        title   = (c.get("title")   or "—")[:19]
        email   = (c.get("email")   or "—")[:29]
        company = (c.get("company") or "—")[:19]
        print(f"  {i:<4} {name:<22} {title:<20} {email:<30} {company}")

    logger.divider()
    print(f"\n  {len(contacts)} email(s) will be sent. This cannot be undone.\n")

    while True:
        answer = input("  Type  YES  to send, or  NO  to abort: ").strip().upper()
        if answer == "YES":
            logger.success("Confirmed. Firing emails...\n")
            return True
        elif answer in ("NO", "N", ""):
            logger.warn("Aborted by user. No emails sent.")
            return False
        else:
            print("  Please type YES or NO.")
