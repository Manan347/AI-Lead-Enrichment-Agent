
from scraper import scrape_website


test_cases = [
    (
        "Invalid domain",
        "https://this-domain-does-not-exist-12345.com"
    ),
    (
        "404 page",
        "https://example.com/this-page-does-not-exist-12345"
    )
]


print("\n========== RESILIENCE TESTING ==========\n")

for name, url in test_cases:

    print(f"\nTesting: {name}")

    try:

        result = scrape_website(url)

        if result is None:

            print(f"PASS: {name} handled safely")

        else:

            print(f"Completed: {name}")
            print("Website returned scrapeable content.")

    except Exception as error:

        print(f"FAIL: Unexpected exception: {error}")

print("\n========== TESTING COMPLETED ==========")
