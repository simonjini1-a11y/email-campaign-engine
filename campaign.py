"""
Orchestrates one campaign send: dedupe/filter against the blacklist, tag
every link with UTM parameters under one campaign id, compose the body
per brand/language, and send in rate-limited batches.
"""

from dataclasses import dataclass
from urllib.parse import quote

from utm_links import make_campaign_id, with_utm
from blacklist import Blacklist
from composer import Brand, compose_html, compose_subject
from sender import MockMailSender


@dataclass
class CampaignResult:
    campaign_id: str
    brand: str
    recipients_in: int
    recipients_sent: int
    blocked: int


class CampaignEngine:
    def __init__(self, blacklist: Blacklist, sender: MockMailSender):
        self._blacklist = blacklist
        self._sender = sender

    def run(
        self,
        brand: Brand,
        slug: str,
        subject: str,
        body_html: str,
        link_url: str,
        recipients: list,
        unsubscribe_base_url: str = "https://example.com/unsubscribe",
    ) -> CampaignResult:
        campaign_id = make_campaign_id(brand.name, slug)

        allowed = self._blacklist.filter_recipients(recipients)
        blocked = len(recipients) - len(allowed)

        tagged_link = with_utm(link_url, campaign_id=campaign_id)
        tagged_body = body_html.format(link=tagged_link)

        final_subject = compose_subject(brand, subject)
        sent_count = 0
        for email in allowed:
            unsub_url = with_utm(
                f"{unsubscribe_base_url}?email={quote(email, safe='')}", campaign_id=campaign_id
            )
            html = compose_html(brand, tagged_body, unsub_url)
            self._sender.send(email, final_subject, html)
            sent_count += 1

        return CampaignResult(
            campaign_id=campaign_id,
            brand=brand.name,
            recipients_in=len(recipients),
            recipients_sent=sent_count,
            blocked=blocked,
        )
