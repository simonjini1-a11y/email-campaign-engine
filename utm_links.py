"""
Builds UTM-tagged links and short campaign IDs so every click in a mass
email can be traced back to the exact campaign, brand and recipient segment
that sent it.
"""

import hashlib
import re
import time
from urllib.parse import urlencode, urlparse, urlunparse, parse_qsl


def _slug(text: str) -> str:
    """A short ASCII-safe slug for use inside an id (brand names may be in Hebrew)."""
    ascii_only = text.encode("ascii", "ignore").decode("ascii")
    ascii_only = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_only).strip("-").lower()
    return ascii_only or hashlib.sha1(text.encode()).hexdigest()[:6]


def make_campaign_id(brand: str, slug: str) -> str:
    """A short, stable id for one send of one campaign (safe in subject lines, logs, filenames)."""
    basis = f"{brand}:{slug}:{int(time.time() // 86400)}"  # stable within a day
    return f"{_slug(brand)}-{hashlib.sha1(basis.encode()).hexdigest()[:8]}"


def with_utm(url: str, *, campaign_id: str, source: str = "email", medium: str = "newsletter") -> str:
    """Appends (or replaces) utm_* query params on a URL, keeping any params already there."""
    parts = urlparse(url)
    params = dict(parse_qsl(parts.query))
    params.update(
        {
            "utm_source": source,
            "utm_medium": medium,
            "utm_campaign": campaign_id,
        }
    )
    new_query = urlencode(params)
    return urlunparse(parts._replace(query=new_query))
