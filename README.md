# Email Campaign Engine (sample)

A multi-brand, multi-language marketing campaign engine with UTM tracking, blacklist handling, and paced sending, with no human touching the send button.

## Overview

A small, self-contained example of a pattern I use in production: sending a multi-brand, multi-language marketing campaign with per-click UTM tracking, unsubscribe/blacklist handling, and rate-limited sending — end to end, with no human touching the send button.

This repo uses fictional brands, fictional email addresses and a mocked mail sender. **No company, customer, or employee data of any kind.** It's a clean-room recreation of the architecture behind a real system I built and operate across multiple brands and languages (Hebrew/English), with a large volume of campaigns and sends tracked, UTM tracking on every link.

## Architecture

![Architecture diagram](architecture.png)

recipients -> campaign id (`utm_links.py`) -> blacklist filter (`blacklist.py`) -> UTM-tagged links -> per-brand/per-language body (`composer.py`) -> paced send (`sender.py`) -> campaign result (`campaign.py`)

1. **`utm_links.py`** — builds a stable campaign id and tags every outgoing link with `utm_source` / `utm_medium` / `utm_campaign`, so clicks can be traced back to the exact send.
2. **`blacklist.py`** — a simple persisted opt-out list; every recipient is checked against it before anything is sent, and never removed once added.
3. **`composer.py`** — builds the HTML body per brand and language (including RTL for Hebrew), with the unsubscribe link baked in.
4. **`sender.py`** — a mocked mail sender with the same shape as a real SMTP/Outlook send: one call per recipient, paced in batches so a real mail server wouldn't throttle or flag the sending account.
5. **`campaign.py`** — the orchestrator: filter the blacklist, tag the links, compose the body, send, and report what happened.

## Key features (what's production-grade here)

The interesting part of a campaign engine isn't sending an email — it's not sending the *same* email to someone twice, not sending it to someone who opted out, and being able to answer "which campaign drove this click?" six months later. That's what `blacklist.py` and `utm_links.py` are for.

- Persisted, append-only opt-out list shared by every brand (`blacklist.py`)
- Stable campaign id and UTM tags on every link, including the unsubscribe link (`utm_links.py`)
- Per-brand, per-language composition with RTL support for Hebrew (`composer.py`)
- Send pacing in batches (`sender.py`)
- Tests covering UTM tagging, blacklist and RTL (`tests/test_campaign.py`)

## Tech stack

Python 3, standard library only (no external runtime dependencies). `pytest` for tests. Mocked mail sender in place of the real SMTP/Outlook integration used in production.

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q
python demo.py      # sends two fictional campaigns, one brand per language
```

## What this is not

This is not the production code. It sends no real email (the sender is a mock that only records what it would send), contains no real business logic specific to any employer, no customer data, and no credentials. It exists to show the pattern.

## License

All rights reserved — see [LICENSE](LICENSE). This is a public portfolio demo; viewing is welcome, but reuse requires permission.
