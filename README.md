# WINDOWS13 BOT

A Python starter project for a Rubika bot.

## Current status

- `main.py`: platform-independent text checks (blocked words, links, message-rate detection).
- `requirements.txt`: Rubika Bot API library dependency.
- The moderation helpers are **not yet connected to incoming group updates**. This repository is not a running guard bot yet.

## Setup

1. Use Python 3.10 or newer.
2. Install dependencies: `pip install -r requirements.txt`.
3. Set the bot token as an environment variable named `RUBIKA_BOT_TOKEN`.
4. Run: `python main.py`.

Never commit a real token, password, or private key. If a token is exposed, revoke it and create a replacement.

## Next development step

Implement and test the Rubika update handler and verify the library's group-message and moderation method support before enabling any automatic message removal or member restrictions.
