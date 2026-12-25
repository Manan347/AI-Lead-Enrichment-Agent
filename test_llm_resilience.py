
from unittest.mock import patch, MagicMock

from llm_processor import (
    is_retryable_error,
    enrich_company_info
)


print("\n========== GEMINI RESILIENCE TESTING ==========\n")


# TEST 1: Retryable errors

print("TEST 1: Temporary API errors")

errors = [
    Exception("Rate limit exceeded"),
    Exception("Service unavailable"),
    Exception("Connection timeout")
]

for error in errors:

    result = is_retryable_error(error)

    if result:
        print(f"PASS: Detected temporary error: {error}")
    else:
        print(f"FAIL: Error not detected: {error}")


# TEST 2: Permanent error

print("\nTEST 2: Permanent API error")

error = Exception("Invalid API key")

result = is_retryable_error(error)

if not result:
    print("PASS: Permanent error correctly identified")
else:
    print("FAIL: Permanent error incorrectly marked retryable")


# TEST 3: Missing website information

print("\nTEST 3: Missing website information")

result = enrich_company_info(
    None,
    "Test Company"
)

if result is None:
    print("PASS: Missing information handled safely")
else:
    print("FAIL: Unexpected result")


# TEST 4: Empty Gemini response

print("\nTEST 4: Empty Gemini response")

mock_response = MagicMock()
mock_response.text = ""

with patch(
    "llm_processor.client.models.generate_content",
    return_value=mock_response
):

    result = enrich_company_info(
        {
            "url": "https://example.com",
            "content": "Example company website",
            "pages": []
        },
        "Example Company"
    )

    if result is None:
        print("PASS: Empty Gemini response handled safely")
    else:
        print("FAIL: Unexpected result")


print("\n========== TESTING COMPLETED ==========")
