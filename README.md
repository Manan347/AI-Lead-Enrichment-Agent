# AI Lead Enrichment Agent

An AI-powered company research and lead enrichment system that automatically extracts company information from websites, enriches it using Google Gemini, validates structured data, and evaluates lead quality using an automated scoring system.

## 1. Project Overview

The AI Lead Enrichment Agent automates the process of researching companies and collecting useful business information.

The application accepts company names and website URLs through a CSV file. It visits company websites, discovers relevant internal pages, extracts useful information, and uses Google Gemini to generate structured company profiles.

Each enriched company is validated using Pydantic and evaluated using a Python-based lead scoring system.

## 2. Key Features

- Automated website scraping using Playwright.
- Internal company page discovery.
- HTML parsing and text extraction using BeautifulSoup.
- Email and phone number extraction.
- Company description and industry identification.
- Target audience identification.
- Leadership and team member extraction.
- Google Gemini AI-powered enrichment.
- Structured data validation using Pydantic.
- Confidence score generation.
- Automated lead quality scoring.
- JSON and CSV output generation.
- Error handling and retry mechanisms.
- Partial failure handling.
- Logging and debugging support.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core development |
| Playwright | Browser automation |
| BeautifulSoup | HTML parsing |
| Google Gemini | AI-powered enrichment |
| Pydantic | Data validation |
| Pandas | Data processing |
| Streamlit | Dashboard interface |
| Plotly | Data visualization |
| JSON / CSV | Data storage |

## 4. Project Structure

```text
AI-Lead-Enrichment-Agent/
│
├── data/
│   └── leads.csv
│
├── output/
│   ├── enriched_leads.json
│   └── enriched_leads.csv
│
├── logs/
│
├── main.py
├── scraper.py
├── extractor.py
├── llm_processor.py
├── schemas.py
├── lead_scoring.py
├── config.py
├── utils.py
├── app.py
│
├── test_scraper.py
├── test_schemas.py
├── test_lead_scoring.py
├── test_resilience.py
├── test_llm_resilience.py
├── test_partial_failure.py
│
├── requirements.txt
├── .env
└── README.md
```

## 5. Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Lead-Enrichment-Agent
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install the Playwright browser:

```bash
python -m playwright install chromium
```

## 6. Environment Configuration

Create a `.env` file in the project root.

Add:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_configured_gemini_model
```

Never upload your actual API key to GitHub.

## 7. Input Format

Add company information to:

`data/leads.csv`

Example:

```csv
company_name,website
Postman,https://postman.com
Supabase,https://supabase.com
Vapi,https://vapi.ai
```

## 8. Running the Application

Activate your virtual environment and execute:

```bash
python main.py
```

The application performs the following operations:

1. Reads company details from the CSV file.
2. Scrapes company websites.
3. Discovers relevant internal pages.
4. Extracts company information.
5. Enriches information using Google Gemini.
6. Validates the generated data.
7. Calculates lead quality scores.
8. Saves enriched results.

## 9. Output

The application generates two files:

**enriched_leads.json**

Contains structured company profiles, including descriptions, industry, location, services, contact information, team members, evidence URLs, confidence scores and lead scores.

**enriched_leads.csv**

Contains the enriched company information in tabular format.

Both files are generated inside the `output/` directory.

## 10. Lead Scoring Methodology

The application evaluates companies using the following scoring criteria:

| Criteria | Maximum Points |
|---|---:|
| Company information | 25 |
| Contact information | 25 |
| Industry and audience | 20 |
| Verified team information | 15 |
| Supporting evidence | 15 |
| **Total** | **100** |

Lead quality classification:

- 80–100: High Potential
- 60–79: Medium Potential
- Below 60: Low Potential
- Insufficient evidence: Needs Further Research

## 11. Error Handling and Testing

The project includes tests for:

- Website scraping.
- Schema validation.
- Lead scoring.
- Invalid website domains.
- HTTP 404 responses.
- Temporary Gemini API errors.
- Permanent API errors.
- Missing website information.
- Empty Gemini responses.
- Partial company processing failures.

Run individual tests using:

```bash
python test_scraper.py
python test_schemas.py
python test_lead_scoring.py
python test_resilience.py
python test_llm_resilience.py
python test_partial_failure.py
```

## 12. Limitations

- Extracted information depends on publicly accessible website content.
- Some websites may block automated browsing.
- AI-generated information requires source verification.
- Some companies may not publicly disclose contact details or leadership information.
- Lead scores represent data completeness and evidence quality, not guaranteed sales conversion probability.

## 13. Future Improvements

- Integration with additional business data sources.
- More advanced company verification.
- Improved leadership and LinkedIn discovery.
- Database integration.
- Automated lead prioritization.
- Advanced reporting and analytics.

## 14. Conclusion

The AI Lead Enrichment Agent demonstrates how web scraping, artificial intelligence, structured validation and automated scoring can be combined to streamline company research and business lead enrichment.

The system reduces manual research effort and generates structured, evidence-based company profiles.

---

**Developed as an AI Lead Enrichment project.**