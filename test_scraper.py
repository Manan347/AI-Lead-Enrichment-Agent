
from scraper import scrape_website
from extractor import extract_company_info

url = "https://postman.com"

print("\nScraping website...")

scraped_data = scrape_website(url)

if scraped_data:

    print("Scraping successful!")

    print("\nExtracting company information...")

    extracted_data = extract_company_info(scraped_data)

    if extracted_data:

        print("\nExtraction successful!")

        print("\nCompany Information:")
        print(extracted_data)

    else:
        print("Information extraction failed!")

else:
    print("Website scraping failed!")
