
from lead_scoring import score_all_leads

sample_leads = [
    {
        "company_name": "Postman",
        "website": "https://postman.com",
        "description": "API development platform",
        "industry": "Software Development",
        "services": "API Testing, API Monitoring",
        "target_audience": ["Developers", "Enterprises"],
        "contact_emails": ["info@postman.com"],
        "email_details": [
            {
                "email": "info@postman.com",
                "category": "General"
            }
        ],
        "team_members": [],
        "evidence_urls": [
            "https://postman.com",
            "https://postman.com/company"
        ],
        "source_url": "https://postman.com"
    }
]

results = score_all_leads(sample_leads)

for lead in results:

    print("\nCompany:", lead["company_name"])
    print("Score:", lead["lead_score"])
    print("Quality:", lead["lead_quality"])

    print("\nScore Breakdown:")

    for category, points in lead["score_breakdown"].items():
        print(f"{category}: {points}")
