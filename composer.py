"""
Composes the HTML and plain-text body for one campaign, in whichever
language the brand's template is written in.

Real system: each brand (and each language) has its own template with its
own header/footer and unsubscribe wording. Here there is one small
Hebrew/English template pair so the mechanism is visible without copying
anyone's real branding or marketing copy.
"""

from dataclasses import dataclass


@dataclass
class Brand:
    name: str
    language: str  # "he" or "en"
    homepage: str


_TEMPLATES = {
    "en": {
        "greeting": "Hello,",
        "footer": "You're receiving this because you're a customer of {brand}.",
        "unsub": "Unsubscribe",
    },
    "he": {
        "greeting": "שלום,",
        "footer": "קיבלת מייל זה כי אתה לקוח של {brand}.",
        "unsub": "הסרה מרשימת התפוצה",
    },
}


def is_rtl(language: str) -> bool:
    return language == "he"


def compose_html(brand: Brand, body_html: str, unsubscribe_url: str) -> str:
    t = _TEMPLATES[brand.language]
    direction = "rtl" if is_rtl(brand.language) else "ltr"
    return (
        f'<html dir="{direction}"><body>'
        f"<p>{t['greeting']}</p>"
        f"{body_html}"
        f"<hr/>"
        f"<p style='font-size:12px;color:#666'>{t['footer'].format(brand=brand.name)} "
        f"<a href='{unsubscribe_url}'>{t['unsub']}</a></p>"
        f"</body></html>"
    )


def compose_subject(brand: Brand, base_subject: str) -> str:
    return f"{brand.name} | {base_subject}"
