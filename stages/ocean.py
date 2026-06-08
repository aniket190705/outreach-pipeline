import time
import requests
from utils import logger
import config


OCEAN_BASE_URL = "https://api.ocean.io/v3"


def get_lookalikes(seed_domain: str) -> list[str]:
   
    logger.stage(1, "Ocean.io — Finding lookalike companies")
    logger.info(f"Seed domain : {seed_domain}")
    logger.info(f"Max results : {config.MAX_LOOKALIKES}")

    payload = {
        "size": config.MAX_LOOKALIKES,
        "companiesFilters": {
            "lookalikeDomains": [seed_domain],
        }
    }

    headers = {
        "x-api-token": config.OCEAN_API_KEY,
        "Content-Type": "application/json",
    }

    try:
        resp = requests.post(
            f"{OCEAN_BASE_URL}/search/companies",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
    except requests.exceptions.HTTPError as e:
        _handle_http_error(e, resp)
        return []
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error contacting Ocean.io: {e}")
        return []

    data = resp.json()

    
    raw_list = data.get("companies", [])

    seen = set([seed_domain.lower()])
    unique_domains = []
    for item in raw_list:
        company = item.get("company", item)  
        domain = (
            company.get("domain")
            or company.get("website")
            or ""
        ).strip().lower()
        domain = domain.replace("https://", "").replace("http://", "").replace("www.", "").rstrip("/")

        if domain and domain not in seen:
            seen.add(domain)
            unique_domains.append(domain)

    logger.success(f"Found {len(unique_domains)} lookalike companies")
    for d in unique_domains:
        logger.info(f"  • {d}")

    time.sleep(config.RATE_LIMIT_DELAY)
    return unique_domains


def _handle_http_error(exc, resp):
    code = resp.status_code
    if code == 401:
        logger.error("Ocean.io: Invalid API key. Check OCEAN_API_KEY in your .env.")
    elif code == 400:
        logger.error(f"Ocean.io: Bad request — {resp.text[:300]}")
    elif code == 403:
        logger.error("Ocean.io: Access forbidden. Your plan may not support this endpoint.")
    elif code == 429:
        logger.warn("Ocean.io: Rate limited. Increase RATE_LIMIT_DELAY in .env.")
    else:
        logger.error(f"Ocean.io: HTTP {code} — {resp.text[:300]}")
