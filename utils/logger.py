"""
utils/logger.py — Clean, colored terminal output.
"""

from datetime import datetime


# ANSI colour codes
_RESET  = "\033[0m"
_BOLD   = "\033[1m"
_DIM    = "\033[2m"
_GREEN  = "\033[92m"
_YELLOW = "\033[93m"
_RED    = "\033[91m"
_CYAN   = "\033[96m"
_BLUE   = "\033[94m"
_MAGENTA= "\033[95m"


def _ts() -> str:
    return datetime.now().strftime("%H:%M:%S")


def banner():
    print(f"""
{_BOLD}{_CYAN}
╔══════════════════════════════════════════════════════╗
║        Automated Cold-Outreach Pipeline v1.0         ║
║   Ocean.io → Prospeo → Eazyreach → Brevo            ║
╚══════════════════════════════════════════════════════╝
{_RESET}""")


def stage(num: int, title: str):
    print(f"\n{_BOLD}{_BLUE}[{_ts()}] ── Stage {num}: {title} ──{_RESET}")


def info(msg: str):
    print(f"  {_DIM}[{_ts()}]{_RESET}  {msg}")


def success(msg: str):
    print(f"  {_GREEN}✔{_RESET}  {msg}")


def warn(msg: str):
    print(f"  {_YELLOW}⚠{_RESET}  {msg}")


def error(msg: str):
    print(f"  {_RED}✖{_RESET}  {msg}")


def result(label: str, value):
    print(f"  {_MAGENTA}→{_RESET}  {_BOLD}{label}:{_RESET} {value}")


def divider():
    print(f"  {_DIM}{'─' * 52}{_RESET}")
