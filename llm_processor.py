
import json
import time

from google import genai

from config import GEMINI_API_KEY, GEMINI_MODEL
from schemas import EnrichedLead
from utils import logger


# --------------------------------------------------
# GEMINI CLIENT CONFIGURATION
# --------------------------------------------------

client = (
    genai.Client(api_key=GEMINI_API_KEY)
    if GEMINI_API_KEY
    else None
)

MAX_RETRIES = 3
MAX_CONTENT_LENGTH = 30000


# --------------------------------------------------
# CHECK TEMPORARY API ERRORS
# --------------------------------------------------

def is_retryable_error(error):

    status_code = (
        getattr(error, "status_code", None)
        or getattr(error, "code", None)
    )

    response = getattr(error, "response", None)

    if response is not None:
        status_code = (
            status_code
            or getattr(response, "status_code", None)
        )

    if status_code in (408, 429, 500, 502, 503, 504):
        return True

    message = str(error).lower()

    temporary_errors = [
        "timeout",
        "timed out",
        "connection reset",
        "connection error",
        "service unavailable",
        "high demand",
        "rate limit",
        "resource exhausted",
        "temporarily unavailable"
    ]

    return any(
        phrase in message
        for phrase in temporary_errors
    )


# --------------------------------------------------
# PREPARE WEBSITE INFORMATION
# --------------------------------------------------

def prepare_website_information(extracted_data):

    # Use source URLs collected by extractor.py
    source_urls = extracted_data.get("source_urls", [])

    if not isinstance(source_urls, list):
        source_urls = []

    # Add homepage URL
    if extracted_data.get("url"):
        source_urls.insert(0, extracted_data["url"])

    # Remove duplicate URLs
    source_urls = list(dict.fromkeys(source_urls))

    # Prepare website content
    website_content = extracted_data.get("content", "")

    website_content = website_content[:MAX_CONTENT_LENGTH]

    return {
        "website": extracted_data.get("url"),
        "title": extracted_data.get("title"),
        "description": extracted_data.get("description"),
        "headings": extracted_data.get("headings", []),
        "paragraphs": extracted_data.get("paragraphs", []),
        "emails_found": extracted_data.get("emails", []),
        "phones_found": extracted_data.get("phones", []),
        "source_urls": source_urls,
        "website_content": website_content
    }


# --------------------------------------------------
# BUILD GEMINI PROMPT
# --------------------------------------------------

def build_prompt(company_name, website_information):

    return f"""
You are an expert AI company research assistant.

Analyze the supplied official website information.

COMPANY:
{company_name}

WEBSITE INFORMATION:
{json.dumps(website_information, ensure_ascii=False)}

Extract the following information:

1. company_name
2. website
3. description
4. industry
5. location
6. services
7. target_audience
8. contact_emails
9. email_details
10. team_members
11. evidence_urls
12. confidence_score
13. source_url

STRICT DATA QUALITY RULES:

COMPANY INFORMATION:
- Use only information supported by supplied website data.
- Never invent company information.
- Description should be concise and informative.
- Location must be explicitly supported by the evidence.
- Services must belong to the target company.
- Do not confuse customer locations with company locations.

CONTACT INFORMATION:
- Only use emails present in supplied website data.
- Classify emails as Sales, Support, Legal, Security,
  General or Other.
- Do not invent email addresses.
- Include source URLs when identifiable.

EMAIL DETAILS FORMAT:
Each item must contain:
email, category, source_url.

TEAM MEMBERS:
- Include only verified company founders, executives
  or employees.
- Never include customers or partner-company employees.
- Do not guess job titles.
- Only include LinkedIn URLs found in supplied data.
- Include source_url and evidence.
- Return [] if no verified team members are found.

TEAM MEMBER FORMAT:
name, role, linkedin, source_url, evidence.

EVIDENCE:
- Use only URLs from supplied source_urls.
- Never fabricate evidence URLs.
- Team-member evidence must support company affiliation.

CONFIDENCE:
Return a number between 0.0 and 1.0.
Consider the completeness and reliability of evidence.

IMPORTANT:
- Missing information must be null or an empty list.
- Do not make assumptions.
- Do not invent leadership, emails or locations.
- Do not calculate lead_score or lead_quality.
- Python lead_scoring.py calculates these separately.

Return ONLY valid JSON using this structure:

{{
    "company_name": "{company_name}",
    "website": null,
    "description": null,
    "industry": null,
    "location": null,
    "services": null,
    "target_audience": [],
    "contact_emails": [],
    "email_details": [],
    "team_members": [],
    "evidence_urls": [],
    "confidence_score": 0.0,
    "source_url": null
}}
"""


# --------------------------------------------------
# NORMALIZE GEMINI RESPONSE
# --------------------------------------------------

def normalize_result(result, company_name, website):

    if not isinstance(result, dict):
        raise ValueError(
            "Gemini response is not a JSON object"
        )

    result["company_name"] = company_name

    if not result.get("website"):
        result["website"] = website

    if not result.get("source_url"):
        result["source_url"] = website

    # Normalize list fields
    list_fields = [
        "target_audience",
        "contact_emails",
        "email_details",
        "team_members",
        "evidence_urls"
    ]

    for field in list_fields:

        if not isinstance(result.get(field), list):
            result[field] = []

    # Clean and deduplicate emails
    result["contact_emails"] = list(dict.fromkeys(
        email.strip().lower()
        for email in result["contact_emails"]
        if isinstance(email, str) and email.strip()
    ))

    # Normalize services
    if isinstance(result.get("services"), list):

        result["services"] = ", ".join(
            str(service)
            for service in result["services"]
        ) or None

    # Validate confidence score
    try:

        confidence = float(
            result.get("confidence_score", 0)
        )

    except (ValueError, TypeError):

        confidence = 0.0

    result["confidence_score"] = max(
        0.0,
        min(1.0, confidence)
    )

    # Remove scores generated by Gemini
    result.pop("lead_score", None)
    result.pop("lead_quality", None)
    result.pop("score_breakdown", None)

    return result


# --------------------------------------------------
# MAIN COMPANY ENRICHMENT FUNCTION
# --------------------------------------------------

def enrich_company_info(extracted_data, company_name):

    if not extracted_data:

        logger.error("No extracted data provided")
        return None

    if not client:

        logger.error("GEMINI_API_KEY is missing")
        return None

    try:

        logger.info(
            f"Preparing company information: {company_name}"
        )

        # Step 1: Prepare website information
        website_information = prepare_website_information(
            extracted_data
        )

        # Step 2: Build AI prompt
        prompt = build_prompt(
            company_name,
            website_information
        )

        response = None

        # Step 3: Call Gemini with retry mechanism
        for attempt in range(MAX_RETRIES):

            try:

                logger.info(
                    f"Gemini request attempt "
                    f"{attempt + 1}/{MAX_RETRIES}: "
                    f"{company_name}"
                )

                response = client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json"
                    }
                )

                if not response or not response.text:

                    raise ValueError(
                        "Gemini returned an empty response"
                    )

                break

            except Exception as error:

                if (
                    not is_retryable_error(error)
                    or attempt == MAX_RETRIES - 1
                ):

                    raise

                wait_time = 2 ** (attempt + 1)

                logger.warning(
                    f"Temporary Gemini error for "
                    f"{company_name}: {error}. "
                    f"Retrying in {wait_time} seconds."
                )

                time.sleep(wait_time)

        # Step 4: Parse JSON
        result = json.loads(response.text)

        # Step 5: Normalize response
        result = normalize_result(
            result,
            company_name,
            extracted_data.get("url")
        )

        # Step 6: Validate using Pydantic
        enriched_lead = EnrichedLead.model_validate(result)

        # Step 7: Return structured company data
        logger.info(
            f"Company enrichment successful: {company_name}"
        )

        return enriched_lead.model_dump(mode="json")

    except Exception as error:

        logger.error(
            f"Gemini enrichment failed for "
            f"{company_name}: {error}"
        )

        return None
