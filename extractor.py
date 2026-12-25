
from bs4 import BeautifulSoup
import re

from utils import clean_text, logger


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_PAGE_CHARS = 6000
MAX_TOTAL_CHARS = 30000
MIN_PARAGRAPH_LENGTH = 30


# --------------------------------------------------
# REMOVE UNNECESSARY WEBSITE ELEMENTS
# --------------------------------------------------

def remove_unnecessary_elements(soup):

    # Remove HTML elements that do not contain
    # useful company information
    for tag in soup([
        "script",
        "style",
        "noscript",
        "svg",
        "iframe",
        "canvas",
        "nav",
        "footer",
        "aside"
    ]):
        tag.decompose()

    # Remove common navigation and cookie containers
    unwanted_keywords = [
        "cookie-banner",
        "cookie-consent",
        "cookie-notice",
        "cookie-popup",
        "newsletter-popup",
        "modal-overlay",
        "site-footer",
        "site-navigation",
        "breadcrumb"
    ]

    for tag in soup.find_all(True):

        attributes = [
            tag.get("id", "")
        ]

        attributes.extend(tag.get("class", []))

        attributes.append(
            tag.get("role", "")
        )

        combined = " ".join(
            str(value) for value in attributes
        ).lower()

        if any(
            keyword in combined
            for keyword in unwanted_keywords
        ):

            tag.decompose()

    return soup


# --------------------------------------------------
# EXTRACT RELEVANT LINKS
# --------------------------------------------------

def extract_relevant_links(soup, page_url):

    links = []

    for anchor in soup.find_all("a", href=True):

        href = anchor.get("href", "").strip()

        text = clean_text(
            anchor.get_text(" ", strip=True)
        )

        if not href:
            continue

        if "linkedin.com/in/" in href.lower():

            links.append({
                "text": text,
                "url": href,
                "type": "linkedin"
            })

        elif any(
            keyword in (href + " " + text).lower()
            for keyword in [
                "about",
                "team",
                "leadership",
                "company",
                "contact",
                "founder"
            ]
        ):

            links.append({
                "text": text,
                "url": href,
                "type": "company_information"
            })

    return links


# --------------------------------------------------
# EXTRACT EMAILS
# --------------------------------------------------

def extract_emails(soup, page_text):

    emails = []

    # Extract emails from visible text
    emails.extend(
        re.findall(
            r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+',
            page_text
        )
    )

    # Extract emails from mailto links
    for anchor in soup.find_all(
        "a",
        href=re.compile(r"^mailto:", re.I)
    ):

        email = anchor.get("href", "")

        email = re.sub(
            r"^mailto:",
            "",
            email,
            flags=re.I
        ).split("?")[0]

        if email:
            emails.append(email)

    return list(dict.fromkeys(emails))


# --------------------------------------------------
# EXTRACT PHONE NUMBERS
# --------------------------------------------------

def extract_phones(soup, page_text):

    phones = []

    phones.extend(
        re.findall(
            r'\+?\d[\d\s().-]{7,}\d',
            page_text
        )
    )

    # Extract phone numbers from tel links
    for anchor in soup.find_all(
        "a",
        href=re.compile(r"^tel:", re.I)
    ):

        phone = anchor.get("href", "")

        phone = re.sub(
            r"^tel:",
            "",
            phone,
            flags=re.I
        )

        if phone:
            phones.append(phone)

    return list(dict.fromkeys(phones))


# --------------------------------------------------
# EXTRACT SINGLE PAGE INFORMATION
# --------------------------------------------------

def extract_page_information(page_data):

    html = page_data.get("html", "")

    page_url = page_data.get("url", "")

    if not html:
        logger.warning(
            f"No HTML content available: {page_url}"
        )

        return None

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    soup = remove_unnecessary_elements(soup)

    # Page title
    title = ""

    if soup.title:
        title = clean_text(
            soup.title.get_text(" ", strip=True)
        )

    # Meta description
    description = ""

    meta = soup.find(
        "meta",
        attrs={
            "name": re.compile(
                "^description$",
                re.I
            )
        }
    )

    if meta:
        description = clean_text(
            meta.get("content", "")
        )

    # Headings
    headings = []

    for tag in soup.find_all([
        "h1",
        "h2",
        "h3"
    ]):

        heading = clean_text(
            tag.get_text(" ", strip=True)
        )

        if heading and heading not in headings:
            headings.append(heading)

    # Paragraphs
    paragraphs = []

    for tag in soup.find_all("p"):

        paragraph = clean_text(
            tag.get_text(" ", strip=True)
        )

        if (
            len(paragraph) >= MIN_PARAGRAPH_LENGTH
            and paragraph not in paragraphs
        ):

            paragraphs.append(paragraph)

    # Relevant links
    relevant_links = extract_relevant_links(
        soup,
        page_url
    )

    # Clean visible text
    page_text = clean_text(
        soup.get_text(" ", strip=True)
    )

    # Extract contact information
    emails = extract_emails(
        soup,
        page_text
    )

    phones = extract_phones(
        soup,
        page_text
    )

    # Build useful content instead of sending
    # the entire raw HTML document to Gemini
    useful_content = []

    if title:
        useful_content.append(
            f"TITLE: {title}"
        )

    if description:
        useful_content.append(
            f"DESCRIPTION: {description}"
        )

    if headings:
        useful_content.append(
            "HEADINGS: " + " | ".join(headings)
        )

    if paragraphs:
        useful_content.append(
            "PARAGRAPHS: " + " ".join(paragraphs)
        )

    # Preserve relevant visible contact information
    if emails:
        useful_content.append(
            "EMAILS: " + ", ".join(emails)
        )

    if phones:
        useful_content.append(
            "PHONES: " + ", ".join(phones)
        )

    page_content = "\n".join(
        useful_content
    )

    # Apply individual page limit
    page_content = page_content[:MAX_PAGE_CHARS]

    return {
        "url": page_url,
        "title": title,
        "description": description,
        "headings": headings,
        "paragraphs": paragraphs,
        "emails": emails,
        "phones": phones,
        "links": relevant_links,
        "content": page_content
    }


# --------------------------------------------------
# MAIN COMPANY INFORMATION EXTRACTOR
# --------------------------------------------------

def extract_company_info(scraped_data):

    if not scraped_data:

        logger.error(
            "No scraped data provided"
        )

        return None

    # Get all scraped pages
    pages = scraped_data.get("pages", [])

    # Backward compatibility
    if not pages:

        pages = [{
            "url": scraped_data.get("url", ""),
            "title": scraped_data.get("title", ""),
            "content": scraped_data.get("content", ""),
            "html": scraped_data.get("html", "")
        }]

    extracted_pages = []

    all_titles = []
    all_descriptions = []
    all_headings = []
    all_paragraphs = []
    all_emails = []
    all_phones = []
    all_links = []
    source_urls = []

    seen_paragraphs = set()

    # Process every website page
    for page_data in pages:

        try:

            page_result = extract_page_information(
                page_data
            )

            if not page_result:
                continue

            extracted_pages.append(
                page_result
            )

            page_url = page_result["url"]

            if page_url:
                source_urls.append(page_url)

            if page_result["title"]:
                all_titles.append(
                    page_result["title"]
                )

            if page_result["description"]:
                all_descriptions.append(
                    page_result["description"]
                )

            all_headings.extend(
                page_result["headings"]
            )

            # Remove duplicate paragraphs
            for paragraph in page_result["paragraphs"]:

                normalized = paragraph.lower()

                if normalized not in seen_paragraphs:

                    seen_paragraphs.add(normalized)

                    all_paragraphs.append(
                        paragraph
                    )

            all_emails.extend(
                page_result["emails"]
            )

            all_phones.extend(
                page_result["phones"]
            )

            all_links.extend(
                page_result["links"]
            )

        except Exception as error:

            logger.warning(
                f"Page extraction failed for "
                f"{page_data.get('url')}: {error}"
            )

            continue

    # Remove duplicates
    all_titles = list(dict.fromkeys(all_titles))

    all_descriptions = list(
        dict.fromkeys(all_descriptions)
    )

    all_headings = list(
        dict.fromkeys(all_headings)
    )

    all_emails = list(
        dict.fromkeys(all_emails)
    )

    all_phones = list(
        dict.fromkeys(all_phones)
    )

    source_urls = list(
        dict.fromkeys(source_urls)
    )

    # Remove duplicate relevant links
    unique_links = []
    seen_links = set()

    for link in all_links:

        if link["url"] not in seen_links:

            seen_links.add(link["url"])

            unique_links.append(link)

    # Combine page content
    all_content = []

    total_chars = 0

    for page in extracted_pages:

        content = (
            f"PAGE URL: {page['url']}\n"
            f"{page['content']}"
        )

        remaining = MAX_TOTAL_CHARS - total_chars

        if remaining <= 0:
            break

        content = content[:remaining]

        all_content.append(content)

        total_chars += len(content)

    combined_content = "\n\n".join(
        all_content
    )

    # Final structured output
    result = {

        "url": scraped_data.get("url"),

        "title": " | ".join(all_titles),

        "description": " ".join(
            all_descriptions
        ),

        "headings": all_headings,

        "paragraphs": all_paragraphs,

        "emails": all_emails,

        "phones": all_phones,

        "links": unique_links,

        "source_urls": source_urls,

        "pages": extracted_pages,

        "content": combined_content
    }

    # Logging
    logger.info(
        f"Extracted information from "
        f"{len(extracted_pages)} website pages"
    )

    logger.info(
        f"Found {len(all_emails)} email addresses "
        f"and {len(all_phones)} phone numbers"
    )

    logger.info(
        f"Discovered {len(unique_links)} relevant links"
    )

    logger.info(
        f"Optimized content size: "
        f"{len(combined_content)} characters"
    )

    logger.info(
        "Company information extraction successful"
    )

    return result
