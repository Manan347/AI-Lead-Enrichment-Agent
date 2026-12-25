
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from urllib.parse import urljoin, urlparse

from utils import clean_text, normalize_url, logger


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_PAGES = 6

PAGE_TIMEOUT = 20000

DEFAULT_TIMEOUT = 10000

PRIORITY_KEYWORDS = [
    "about",
    "leadership",
    "team",
    "management",
    "contact",
    "company",
    "office",
    "location",
    "service",
    "product"
]

EXCLUDED_KEYWORDS = [
    "documentation",
    "docs",
    "blog",
    "community",
    "academy",
    "tutorial",
    "integration",
    "pricing",
    "login",
    "signup",
    "changelog",
    "privacy",
    "terms",
    "support",
    "careers",
    "jobs"
]

HIGH_PRIORITY_KEYWORDS = [
    "about",
    "leadership",
    "team",
    "management",
    "contact",
    "company"
]


# --------------------------------------------------
# DOMAIN VALIDATION
# --------------------------------------------------

def is_same_domain(base_url, target_url):
    """
    Check whether URLs belong to the same hostname.
    """

    base_domain = urlparse(base_url).hostname or ""
    target_domain = urlparse(target_url).hostname or ""

    base_domain = base_domain.lower().removeprefix("www.")
    target_domain = target_domain.lower().removeprefix("www.")

    return (
        bool(base_domain)
        and base_domain == target_domain
    )


# --------------------------------------------------
# HTTP RESPONSE VALIDATION
# --------------------------------------------------

def is_valid_response(response):
    """
    Check whether an HTTP response is successful.
    """

    if response is None:
        return False

    return 200 <= response.status < 300


# --------------------------------------------------
# CAPTCHA AND BOT BLOCK DETECTION
# --------------------------------------------------

def is_blocked_page(page):
    """
    Detect common CAPTCHA and anti-bot pages.
    """

    try:

        title = (page.title() or "").lower()

        body = clean_text(
            page.locator("body").inner_text(timeout=5000)
        ).lower()

        blocking_indicators = [
            "verify you are human",
            "checking your browser",
            "captcha",
            "access denied",
            "unusual traffic",
            "security check",
            "robot or human",
            "automated requests"
        ]

        combined_text = title + " " + body

        return any(
            indicator in combined_text
            for indicator in blocking_indicators
        )

    except Exception:

        return False


# --------------------------------------------------
# INTERNAL LINK DISCOVERY
# --------------------------------------------------

def discover_internal_links(page, base_url):
    """
    Discover and prioritize relevant internal company pages.
    """

    scored_links = []

    visited_links = set()

    try:

        anchors = page.locator("a[href]").evaluate_all(
            """elements => elements.map(a => ({
                href: a.getAttribute('href'),
                text: a.innerText || a.textContent || ''
            }))"""
        )

        for anchor in anchors:

            href = anchor.get("href")

            if not href:
                continue

            absolute_url = urljoin(base_url, href)

            parsed = urlparse(absolute_url)

            # Accept HTTP and HTTPS only
            if parsed.scheme not in ("http", "https"):
                continue

            # Ignore external domains
            if not is_same_domain(base_url, absolute_url):
                continue

            path = parsed.path.lower()

            searchable_text = (
                path + " " + anchor.get("text", "").lower()
            )

            # Exclude irrelevant pages
            if any(
                keyword in searchable_text
                for keyword in EXCLUDED_KEYWORDS
            ):
                continue

            # Exclude downloads and media
            if path.endswith((
                ".pdf",
                ".jpg",
                ".jpeg",
                ".png",
                ".gif",
                ".zip",
                ".doc",
                ".docx",
                ".mp4",
                ".svg"
            )):
                continue

            # Remove query parameters and fragments
            clean_url = parsed._replace(
                query="",
                fragment=""
            ).geturl().rstrip("/")

            if not clean_url:
                continue

            if clean_url == base_url.rstrip("/"):
                continue

            if clean_url in visited_links:
                continue

            visited_links.add(clean_url)

            # Calculate relevance score
            score = 0

            for keyword in PRIORITY_KEYWORDS:

                if keyword in searchable_text:

                    if keyword in HIGH_PRIORITY_KEYWORDS:
                        score += 10
                    else:
                        score += 2

            if score > 0:

                scored_links.append(
                    (score, clean_url)
                )

        # Sort by relevance
        scored_links.sort(
            key=lambda item: item[0],
            reverse=True
        )

        return [
            url for score, url in scored_links
        ]

    except Exception as error:

        logger.warning(
            f"Link discovery failed: {error}"
        )

        return []


# --------------------------------------------------
# SCRAPE WEBSITE
# --------------------------------------------------

def scrape_website(url):
    """
    Scrape homepage and relevant internal company pages.

    Includes:
    - HTTP status validation
    - CAPTCHA detection
    - Timeout handling
    - Internal page failure recovery
    - Structured website output
    """

    try:

        url = normalize_url(url)

        parsed_url = urlparse(url)

        if (
            parsed_url.scheme not in ("http", "https")
            or not parsed_url.hostname
        ):

            logger.error(
                f"Invalid website URL: {url}"
            )

            return None

        logger.info(
            f"Starting website scraping: {url}"
        )

    except Exception as error:

        logger.error(
            f"Invalid website URL: {error}"
        )

        return None

    scraped_pages = []

    try:

        with sync_playwright() as p:

            browser = p.chromium.launch(
                headless=True
            )

            try:

                page = browser.new_page(
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
                    )
                )

                page.set_default_timeout(DEFAULT_TIMEOUT)

                page.set_default_navigation_timeout(
                    PAGE_TIMEOUT
                )

                # ----------------------------------
                # STEP 1: SCRAPE HOMEPAGE
                # ----------------------------------

                logger.info(
                    "Opening company homepage"
                )

                response = page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=PAGE_TIMEOUT
                )

                if not is_valid_response(response):

                    status = (
                        response.status
                        if response else "Unknown"
                    )

                    logger.error(
                        f"Homepage returned HTTP {status}: {url}"
                    )

                    return None

                if is_blocked_page(page):

                    logger.warning(
                        f"Bot blocking detected: {url}"
                    )

                    return None

                homepage_title = page.title()

                homepage_text = clean_text(
                    page.locator("body").inner_text(
                        timeout=DEFAULT_TIMEOUT
                    )
                )

                homepage_html = page.content()

                if not homepage_text:

                    logger.error(
                        f"Homepage contains no readable content: {url}"
                    )

                    return None

                scraped_pages.append({

                    "url": url,

                    "title": homepage_title,

                    "content": homepage_text,

                    "html": homepage_html

                })

                logger.info(
                    "Homepage scraped successfully"
                )

                # ----------------------------------
                # STEP 2: DISCOVER INTERNAL LINKS
                # ----------------------------------

                internal_links = discover_internal_links(
                    page,
                    url
                )

                logger.info(
                    f"Discovered {len(internal_links)} relevant internal links"
                )

                # ----------------------------------
                # STEP 3: SCRAPE INTERNAL PAGES
                # ----------------------------------

                selected_links = internal_links[:MAX_PAGES - 1]

                for link in selected_links:

                    try:

                        logger.info(
                            f"Scraping internal page: {link}"
                        )

                        response = page.goto(
                            link,
                            wait_until="domcontentloaded",
                            timeout=PAGE_TIMEOUT
                        )

                        if not is_valid_response(response):

                            status = (
                                response.status
                                if response else "Unknown"
                            )

                            logger.warning(
                                f"Skipping internal page with HTTP "
                                f"{status}: {link}"
                            )

                            continue

                        if is_blocked_page(page):

                            logger.warning(
                                f"Bot blocking detected on internal page: {link}"
                            )

                            continue

                        title = page.title()

                        content = clean_text(
                            page.locator("body").inner_text(
                                timeout=DEFAULT_TIMEOUT
                            )
                        )

                        html = page.content()

                        if not content:

                            logger.warning(
                                f"Empty content: {link}"
                            )

                            continue

                        scraped_pages.append({

                            "url": link,

                            "title": title,

                            "content": content,

                            "html": html

                        })

                        logger.info(
                            f"Successfully scraped internal page: {link}"
                        )

                    except PlaywrightTimeoutError:

                        logger.warning(
                            f"Page loading timeout: {link}"
                        )

                        continue

                    except Exception as error:

                        logger.warning(
                            f"Failed to scrape internal page "
                            f"{link}: {error}"
                        )

                        continue

                # ----------------------------------
                # STEP 4: CHECK SCRAPING RESULTS
                # ----------------------------------

                if not scraped_pages:

                    logger.error(
                        "No website content extracted"
                    )

                    return None

                # ----------------------------------
                # STEP 5: COMBINE PAGE CONTENT
                # ----------------------------------

                combined_content = "\n\n".join(

                    [
                        f"PAGE URL: {item['url']}\n"
                        f"PAGE TITLE: {item['title']}\n"
                        f"CONTENT: {item['content']}"
                        for item in scraped_pages
                    ]

                )

                logger.info(
                    f"Successfully scraped "
                    f"{len(scraped_pages)} pages from {url}"
                )

                # ----------------------------------
                # STEP 6: RETURN STRUCTURED DATA
                # ----------------------------------

                return {

                    "url": url,

                    "title": homepage_title,

                    "content": combined_content,

                    "html": homepage_html,

                    "pages": scraped_pages

                }

            finally:

                browser.close()

    except PlaywrightTimeoutError:

        logger.error(
            f"Website loading timeout: {url}"
        )

        return None

    except Exception as error:

        logger.error(
            f"Scraping failed for {url}: {error}"
        )

        return None
