
from urllib.parse import urlparse

from utils import logger


def calculate_lead_score(lead):
    """
    Calculate an objective company-data quality score.

    Maximum score: 100 points.

    Company information       : 25 points
    Contact information       : 25 points
    Industry and audience     : 20 points
    Team information          : 15 points
    Supporting evidence       : 15 points
    """

    score = 0
    breakdown = {}

    # --------------------------------
    # 1. Company information (25)
    # --------------------------------

    company_score = 0

    if lead.get("company_name"):
        company_score += 5

    if lead.get("website"):
        company_score += 5

    if lead.get("description"):
        company_score += 10

    if lead.get("services"):
        company_score += 5

    breakdown["company_information"] = company_score
    score += company_score

    # --------------------------------
    # 2. Contact information (25)
    # --------------------------------

    contact_score = 0

    emails = lead.get("contact_emails", [])
    email_details = lead.get("email_details", [])

    if emails:
        contact_score += 10

    if email_details:
        valid_categories = {
            "Sales",
            "Support",
            "Legal",
            "Security",
            "General",
            "Other"
        }

        classified = [
            item for item in email_details
            if item.get("email")
            and item.get("category") in valid_categories
        ]

        if classified:
            contact_score += 10

    if any(
        item.get("category") == "Sales"
        for item in email_details
    ):
        contact_score += 5

    breakdown["contact_information"] = contact_score
    score += contact_score

    # --------------------------------
    # 3. Industry and audience (20)
    # --------------------------------

    industry_score = 0

    if lead.get("industry"):
        industry_score += 10

    if lead.get("target_audience"):
        industry_score += 10

    breakdown["industry_and_audience"] = industry_score
    score += industry_score

    # --------------------------------
    # 4. Team information (15)
    # --------------------------------

    team_score = 0

    team_members = lead.get("team_members", [])

    verified_members = [
        member for member in team_members
        if member.get("name")
        and member.get("role")
        and member.get("evidence")
        and member.get("source_url")
    ]

    if verified_members:
        team_score += 10

    if any(
        member.get("linkedin")
        for member in verified_members
    ):
        team_score += 5

    breakdown["team_information"] = team_score
    score += team_score

    # --------------------------------
    # 5. Supporting evidence (15)
    # --------------------------------

    evidence_score = 0

    evidence_urls = lead.get("evidence_urls", [])

    valid_urls = []

    for url in evidence_urls:

        try:
            parsed = urlparse(url)

            if parsed.scheme in ("http", "https") and parsed.hostname:
                valid_urls.append(url)

        except (ValueError, TypeError):
            continue

    if valid_urls:
        evidence_score += 5

    if len(set(valid_urls)) >= 3:
        evidence_score += 5

    if lead.get("source_url"):
        evidence_score += 5

    breakdown["supporting_evidence"] = evidence_score
    score += evidence_score

    # --------------------------------
    # Final classification
    # --------------------------------

    score = min(score, 100)

    if score >= 80:
        quality = "High Potential"

    elif score >= 60:
        quality = "Medium Potential"

    else:
        quality = "Needs Further Research"

    result = {
        "lead_score": score,
        "lead_quality": quality,
        "score_breakdown": breakdown
    }

    logger.info(
        f"Data quality score for "
        f"{lead.get('company_name')}: {score}/100"
    )

    return result


def score_all_leads(leads):
    """
    Calculate scores for multiple enriched companies.
    """

    scored_leads = []

    for lead in leads:

        try:

            scoring_result = calculate_lead_score(lead)

            updated_lead = lead.copy()
            updated_lead.update(scoring_result)

            scored_leads.append(updated_lead)

        except Exception as e:

            logger.error(
                f"Scoring failed for "
                f"{lead.get('company_name', 'Unknown')}: {e}"
            )

            updated_lead = lead.copy()
            updated_lead["lead_score"] = 0
            updated_lead["lead_quality"] = "Needs Further Research"
            updated_lead["score_breakdown"] = {}

            scored_leads.append(updated_lead)

    return scored_leads
