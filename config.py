"""Minimal config loader for the Kick sharing demo.

Loads `.env` from THIS folder (not the current working directory) and exposes
only the settings the Kick kit needs. This is a trimmed copy of the full
project's config.py, enough to run the kit standalone.

The bridge modules themselves (input/kick_webhook.py, input/kick_sender.py)
read no config; everything is passed to their constructors. This file exists
for demo_main.py and the setup scripts.
"""
import os

_HERE = os.path.dirname(os.path.abspath(__file__))

try:
    from dotenv import load_dotenv
    # interpolate=False: read values literally (python-dotenv would otherwise
    # replace "${...}" inside a value, even in quotes).
    load_dotenv(dotenv_path=os.path.join(_HERE, ".env"), interpolate=False)
except ImportError:
    # .env is optional (settings can come from the OS environment), but if
    # there IS a .env, say it's being ignored - silently running with no
    # channel, no keys etc. was hard to track down.
    if os.path.exists(os.path.join(_HERE, ".env")):
        print("[Kick kit] python-dotenv isn't installed, so the settings in .env are "
              "being IGNORED. Fix: python -m pip install -r requirements.txt")


def _num(name, default, kind=int):
    """A number setting from .env. A typo (or a blank value) is reported and
    the default used, instead of a crash before anything starts."""
    raw = os.getenv(name, "").strip()
    if not raw:
        return kind(default)
    try:
        return kind(raw)
    except ValueError:
        print(f"Warning: {name}={raw!r} in .env isn't a valid number; using {default}.")
        return kind(default)


def _path(value, default):
    """Resolve a relative path against the kit folder, not the CWD."""
    value = (value or "").strip()
    if not value:
        return default
    return os.path.normpath(value if os.path.isabs(value) else os.path.join(_HERE, value))


# --- Kick channel / receiver ---
KICK_ENABLED = os.getenv("KICK_ENABLED", "1") == "1"
KICK_CHANNEL = os.getenv("KICK_CHANNEL", "").strip().lower()
KICK_COMMAND_PREFIX = os.getenv("KICK_COMMAND_PREFIX", "!ask").strip()
KICK_WEBHOOK_PORT = _num("KICK_WEBHOOK_PORT", "8770")
KICK_WEBHOOK_URL = os.getenv("KICK_WEBHOOK_URL", "").strip().rstrip("/")
KICK_WEBHOOK_HEALTH_S = _num("KICK_WEBHOOK_HEALTH_S", "30")
KICK_TUNNEL_URL_FILE = _path(
    os.getenv("KICK_TUNNEL_URL_FILE", ""),
    os.path.join(_HERE, "data", "kick_tunnel_url.txt"),
)

# --- Text replies (optional) ---
KICK_TEXT_REPLIES = os.getenv("KICK_TEXT_REPLIES", "0") == "1"
KICK_CLIENT_ID = os.getenv("KICK_CLIENT_ID", "").strip()
KICK_CLIENT_SECRET = os.getenv("KICK_CLIENT_SECRET", "").strip()
KICK_TOKENS_FILE = _path(
    os.getenv("KICK_TOKENS_FILE", ""),
    os.path.join(_HERE, "kick_tokens.json"),
)
KICK_SEND_INTERVAL_S = _num("KICK_SEND_INTERVAL_S", "2.0", float)

# --- Radeon AI Co-Host mailbox ---
# On by default: demo_main.py drops each "!ask" chat message into the mailbox
# folder the Co-Host reads, and posts the Co-Host's replies back to Kick chat
# (when KICK_TEXT_REPLIES=1). Set KICK_MAILBOX=0 to use demo_main.py on its
# own. The Co-Host looks in the same place by default (<this kit>/mailbox); if
# you move it, set KICK_MAILBOX_DIR to the same folder in both .env files.
KICK_MAILBOX = os.getenv("KICK_MAILBOX", "1") == "1"
KICK_MAILBOX_DIR = _path(os.getenv("KICK_MAILBOX_DIR", ""), os.path.join(_HERE, "mailbox"))

# --- Safety ---
# The account the bot posts as. Used to sanity-check the OAuth result and,
# when set, to ignore the bot's own messages if Kick echoes them back.
KICK_BOT_ACCOUNT = os.getenv("KICK_BOT_ACCOUNT", "").strip().lower()
# Extra usernames to ignore entirely (comma-separated, case-insensitive).
KICK_IGNORED_USERS = [
    u.strip().lower()
    for u in os.getenv("KICK_IGNORED_USERS", "").split(",")
    if u.strip()
]
