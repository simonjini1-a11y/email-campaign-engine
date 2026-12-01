# Email Campaign Engine (sample)

A small, self-contained example of a pattern I use in production: sending a
multi-brand, multi-language marketing campaign with per-click UTM tracking,
unsubscribe/blacklist handling, and rate-limited sending — end to end, with
no human touching the send button.

This repo uses fictional brands, fictional email addresses and a mocked mail
sender. **No company, customer, or employee data of any kind.** It's a
clean-room recreation of the architecture behind a real system I built and
operate across 3 brands and 2 languages (Hebrew/English), ~100+ campaigns
and 85,000+ sends, with UTM tracking on every link.

## What it does

1. **`utm_links.py`** — builds a stable campaign id and tags every outgoing
   link with `utm_source` / `utm_medium` / `utm_campaign`, so clicks can be
   traced back to the exact send.
2. **`blacklist.py`** — a simple persisted opt-out list; every recipient is
   checked against it before anything is sent, and never removed once added.
3. **`composer.py`** — builds the HTML body per brand and language
   (including RTL for Hebrew), with the unsubscribe link baked in.
4. **`sender.py`** — a mocked mail sender with the same shape as a real
   SMTP/Outlook send: one call per recipient, paced in batches so a real
   mail server wouldn't throttle or flag the sending account.
5. **`campaign.py`** — the orchestrator: filter the blacklist, tag the
   links, compose the body, send, and report what happened.

## Run it

```bash
pip install -r requirements.txt
python demo.py      # sends two fictional campaigns, one brand per language
pytest tests/ -v    # 8 tests covering UTM tagging, blacklist and RTL
```

## Why this shape

The interesting part of a campaign engine isn't sending an email — it's not
sending the *same* email to someone twice, not sending it to someone who
opted out, and being able to answer "which campaign drove this click?" six
months later. That's what `blacklist.py` and `utm_links.py` are for.
