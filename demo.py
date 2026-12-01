"""
Runs two fictional brands (one English, one Hebrew) through the same
campaign engine, to show the multi-brand / multi-language mechanism.
"""

from blacklist import Blacklist
from composer import Brand
from sender import MockMailSender
from campaign import CampaignEngine

BRANDS = [
    Brand(name="Acme Labs", language="en", homepage="https://example.com/acme"),
    Brand(name="נורדן מדעים", language="he", homepage="https://example.com/norden"),
]

RECIPIENTS = {
    "Acme Labs": ["alice@buyer-co.example", "bob@othercustomer.example", "blocked@optedout.example"],
    "נורדן מדעים": ["dana@customer.example", "blocked@optedout.example"],
}

if __name__ == "__main__":
    blacklist = Blacklist(path="demo_blacklist.txt")
    blacklist.add("blocked@optedout.example", reason="unsubscribed")

    sender = MockMailSender(batch_size=2, pause_seconds=0)
    engine = CampaignEngine(blacklist, sender)

    for brand in BRANDS:
        result = engine.run(
            brand=brand,
            slug="autumn-catalog",
            subject="New in the catalog",
            body_html="<p>Check out what's new: <a href='{link}'>view catalog</a></p>",
            link_url=brand.homepage + "/catalog",
            recipients=RECIPIENTS[brand.name],
        )
        print(
            f"{result.brand}: {result.recipients_sent}/{result.recipients_in} sent, "
            f"{result.blocked} blocked (campaign {result.campaign_id})"
        )

    print(f"\nTotal emails in sender log: {len(sender.sent_log)}")
