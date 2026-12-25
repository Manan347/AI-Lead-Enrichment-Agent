
import csv
import json
from pathlib import Path

from scraper import scrape_website
from extractor import extract_company_info
from llm_processor import enrich_company_info
from lead_scoring import score_all_leads
from utils import logger


# Project directories
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "leads.csv"

OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)


def process_lead(company_name, website):

    logger.info(f"Processing company: {company_name}")

    try:

        # STEP 1: Website scraping
        scraped_data = scrape_website(website)

        if not scraped_data:

            logger.error(
                f"Scraping failed: {company_name}"
            )

            return None

        # STEP 2: Information extraction
        extracted_data = extract_company_info(
            scraped_data
        )

        if not extracted_data:

            logger.error(
                f"Extraction failed: {company_name}"
            )

            return None

        # STEP 3: Gemini AI enrichment
        enriched_data = enrich_company_info(
            extracted_data,
            company_name
        )

        if not enriched_data:

            logger.error(
                f"AI enrichment failed: {company_name}"
            )

            return None

        logger.info(
            f"Successfully enriched: {company_name}"
        )

        return enriched_data

    except Exception as e:

        logger.error(
            f"Error processing {company_name}: {e}"
        )

        return None


def save_json(results, json_file):

    with open(
        json_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )


def save_csv(results, csv_file):

    if not results:
        return

    # Collect all fields from the results
    fieldnames = list(dict.fromkeys(
        key
        for lead in results
        for key in lead.keys()
    ))

    with open(
        csv_file,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for lead in results:

            row = {}

            for field in fieldnames:

                value = lead.get(field)

                # Convert nested lists and dictionaries
                # into JSON strings for CSV compatibility
                if isinstance(value, (list, dict)):

                    value = json.dumps(
                        value,
                        ensure_ascii=False
                    )

                row[field] = value

            writer.writerow(row)


def main():

    logger.info(
        "Starting AI Lead Enrichment Agent"
    )

    # Check input file
    if not INPUT_FILE.exists():

        logger.error(
            f"Input file not found: {INPUT_FILE}"
        )

        return

    results = []

    # STEP 1: Read CSV
    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(
            line for line in file if line.strip()
        )

        # Normalize CSV headers
        if reader.fieldnames:

            reader.fieldnames = [
                name.strip().lower()
                for name in reader.fieldnames
            ]

        print(
            "Detected CSV columns:",
            reader.fieldnames
        )

        required_columns = {
            "company_name",
            "website"
        }

        if not required_columns.issubset(
            reader.fieldnames or []
        ):

            logger.error(
                "CSV must contain company_name "
                "and website columns"
            )

            return

        # STEP 2: Process each company
        for lead in reader:

            company_name = (
                lead.get("company_name") or ""
            ).strip()

            website = (
                lead.get("website") or ""
            ).strip()

            if not company_name or not website:

                logger.warning(
                    "Skipping incomplete lead"
                )

                continue

            enriched_data = process_lead(
                company_name,
                website
            )

            if enriched_data:
                results.append(enriched_data)

    # STEP 3: Apply Python-based lead scoring
    if results:

        logger.info(
            "Starting automated lead quality scoring"
        )

        results = score_all_leads(results)

        # Display scoring results
        print("\n========== LEAD SCORING RESULTS ==========")

        for lead in results:

            print(
                f"\nCompany: {lead.get('company_name')}"
            )

            print(
                f"Score: {lead.get('lead_score')}/100"
            )

            print(
                f"Quality: {lead.get('lead_quality')}"
            )

            print(
                "Breakdown:",
                lead.get("score_breakdown", {})
            )

        print(
            "\n=========================================="
        )

        # STEP 4: Save output files
        json_file = (
            OUTPUT_DIR / "enriched_leads.json"
        )

        csv_file = (
            OUTPUT_DIR / "enriched_leads.csv"
        )

        save_json(
            results,
            json_file
        )

        save_csv(
            results,
            csv_file
        )

        logger.info(
            f"Successfully enriched and scored "
            f"{len(results)} companies"
        )

        logger.info(
            f"JSON saved: {json_file}"
        )

        logger.info(
            f"CSV saved: {csv_file}"
        )

    else:

        logger.warning(
            "No companies were successfully enriched"
        )

    logger.info(
        "AI Lead Enrichment Agent finished"
    )


if __name__ == "__main__":
    main()
