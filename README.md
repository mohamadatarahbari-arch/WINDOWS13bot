# WINDOWS13 BOT

A Python starter project for a Rubika group moderation bot with a Persian web dashboard.

## Current status

- `main.py`: platform-independent text checks (blocked words, links, message-rate detection).
- `panel.py`: responsive Persian admin dashboard with password-protected login and local moderation settings.
- The web dashboard is a configuration interface. It does **not** yet receive live Rubika group updates or execute moderation actions.
- A verified Rubika update adapter and tested moderation methods are still required before live group moderation is enabled.

## Run locally

1. Use Python 3.10 or newer.
2. Install dependencies: `pip install -r requirements.txt`.
3. Set private environment variables:
   - `PANEL_PASSWORD`: a strong password for the dashboard.
   - `PANEL_SECRET_KEY`: a long random secret used to protect sessions.
   - `RUBIKA_BOT_TOKEN`: the bot token, once the Rubika adapter is implemented.
4. Start the dashboard: `python panel.py`.
5. Open `http://localhost:8080`.

On a hosting provider, set the same values in its private Environment Variables/Secrets section. Do not put secrets in source files or commit them to GitHub.

## Next development step

Implement and test the Rubika update handler and verify the library's group-message and moderation method support before enabling automatic message removal or member restrictions.
