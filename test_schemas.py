
from schemas import EnrichedLead

company = EnrichedLead(
    company_name="Example Company",
    website="https://example.com",
    description="Example software company",
    industry="Software Development",
    location=None,
    services="Software Development, API Services",

    target_audience=[
        "Developers",
        "Businesses"
    ],

    contact_emails=[
        "sales@example.com",
        "support@example.com"
    ],

    email_details=[
        {
            "email": "sales@example.com",
            "category": "Sales",
            "source_url": "https://example.com/contact"
        },
        {
            "email": "support@example.com",
            "category": "Support",
            "source_url": "https://example.com/contact"
        }
    ],

    team_members=[
        {
            "name": "John Doe",
            "role": "CEO",
            "linkedin": "https://linkedin.com/in/johndoe",
            "source_url": "https://example.com/about",
            "evidence": "Identified as CEO on the company About page."
        }
    ],

    evidence_urls=[
        "https://example.com/about",
        "https://example.com/contact"
    ],

    confidence_score=0.90,
    lead_score=85,
    lead_quality="High Potential",
    source_url="https://example.com"
)

print("\nSchema Validation Successful!")
print(company.model_dump_json(indent=4))
