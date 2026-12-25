
import logging
import re
from pathlib import Path
from urllib.parse import urlparse

# Project directories
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "agent.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("lead_agent")


# Clean extracted website text
def clean_text(text):
    if not text:
        return ""

    text = re.sub(r"\s+", " ", text)
    return text.strip()


# Normalize website URLs
def normalize_url(url):
    if not url or not url.strip():
        raise ValueError("Website URL cannot be empty")

    url = url.strip()

    if not urlparse(url).scheme:
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Invalid website URL")

    return url.rstrip("/")


# Validate website URLs
def is_valid_url(url):
    try:
        normalize_url(url)
        return True
    except (ValueError, AttributeError):
        return False
