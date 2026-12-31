"""
Self-test suite for the campaign engine demo.
"""

import sys
import os
from urllib.parse import urlparse, parse_qsl

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utm_links import make_campaign_id, with_utm
from blacklist import Blacklist
from composer import Brand, compose_html, compose_subject, is_rtl
from sender import MockMailSender
from campaign import CampaignEngine


def test_utm_link_carries_campaign_id():
    cid = make_campaign_id("Acme Labs", "autumn")
    url = with_utm("https://example.com/catalog", campaign_id=cid)
    assert f"utm_campaign={cid}" in url
    assert "utm_source=email" in url


def test_utm_preserves_existing_query_params():
    cid = "test-123"
    url = with_utm("https://example.com/catalog?ref=abc", campaign_id=cid)
    assert "ref=abc" in url
    assert f"utm_campaign={cid}" in url


def test_blacklist_blocks_known_email(tmp_path):
    bl = Blacklist(path=str(tmp_path / "bl.txt"))
    bl.add("blocked@example.com")
    assert bl.is_blocked("blocked@example.com") is True
    assert bl.is_blocked("BLOCKED@example.com") is True
    assert bl.is_blocked("ok@example.com") is False


def test_blacklist_filters_recipient_list(tmp_path):
    bl = Blacklist(path=str(tmp_path / "bl.txt"))
    bl.add("blocked@example.com")
    result = bl.filter_recipients(["a@example.com", "blocked@example.com", "b@example.com"])
    assert result == ["a@example.com", "b@example.com"]


def test_compose_html_sets_rtl_for_hebrew_brand():
    brand = Brand(name="נורדן", language="he", homepage="https://example.com")
    assert is_rtl(brand.language) is True
    html = compose_html(brand, "<p>body</p>", "https://example.com/unsub")
    assert 'dir="rtl"' in html


def test_compose_html_sets_ltr_for_english_brand():
    brand = Brand(name="Acme", language="en", homepage="https://example.com")
    html = compose_html(brand, "<p>body</p>", "https://example.com/unsub")
    assert 'dir="ltr"' in html


def test_compose_subject_prefixes_brand():
    brand = Brand(name="Acme Labs", language="en", homepage="https://example.com")
    assert compose_subject(brand, "Sale") == "Acme Labs | Sale"


def test_campaign_run_skips_blacklisted_and_sends_rest(tmp_path):
    bl = Blacklist(path=str(tmp_path / "bl.txt"))
    bl.add("blocked@example.com")
    sender = MockMailSender()
    engine = CampaignEngine(bl, sender)
    brand = Brand(name="Acme Labs", language="en", homepage="https://example.com")

    result = engine.run(
        brand=brand,
        slug="autumn",
        subject="Sale",
        body_html="<p><a href='{link}'>shop</a></p>",
        link_url="https://example.com/catalog",
        recipients=["a@example.com", "blocked@example.com"],
    )

    assert result.recipients_in == 2
    assert result.recipients_sent == 1
    assert result.blocked == 1
    assert len(sender.sent_log) == 1
    assert sender.sent_log[0]["to"] == "a@example.com"


def test_unsubscribe_link_survives_plus_addressing(tmp_path):
    """A '+' in an email (e.g. gmail sub-addressing) must round-trip through the
    unsubscribe link unchanged -- not get silently turned into a space by the
    query-string encoding, which would make a recipient's opt-out click record
    the wrong address and leave the real one still receiving campaigns."""
    bl = Blacklist(path=str(tmp_path / "bl.txt"))
    sender = MockMailSender()
    captured_html = {}

    original_send = sender.send

    def capturing_send(to_email, subject, html_body):
        captured_html[to_email] = html_body
        original_send(to_email, subject, html_body)

    sender.send = capturing_send
    engine = CampaignEngine(bl, sender)
    brand = Brand(name="Acme Labs", language="en", homepage="https://example.com")

    plus_email = "alice+tag@buyer.example"
    engine.run(
        brand=brand,
        slug="autumn",
        subject="Sale",
        body_html="<p><a href='{link}'>shop</a></p>",
        link_url="https://example.com/catalog",
        recipients=[plus_email],
    )

    html = captured_html[plus_email]
    start = html.rindex("href='")  # the unsubscribe link is the last href in the body
    end = html.index("'", start + len("href='"))
    unsub_url = html[start + len("href='") : end]
    parsed_email = dict(parse_qsl(urlparse(unsub_url).query))["email"]
    assert parsed_email == plus_email


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__, "-v"]))
