
import csv
import json
import tempfile

from pathlib import Path
from unittest.mock import patch

import main


print("\n========== PARTIAL FAILURE TESTING ==========\n")


with tempfile.TemporaryDirectory() as temp_dir:

    temp_path = Path(temp_dir)

    input_file = temp_path / "leads.csv"
    output_dir = temp_path / "output"

    output_dir.mkdir()

    # Create test CSV
    with open(
        input_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["company_name", "website"]
        )

        writer.writeheader()

        writer.writerow({
            "company_name": "Postman",
            "website": "https://postman.com"
        })

        writer.writerow({
            "company_name": "Invalid Company",
            "website": "https://invalid-example.com"
        })

        writer.writerow({
            "company_name": "Supabase",
            "website": "https://supabase.com"
        })

    # Redirect main.py to temporary test files
    with (
        patch.object(main, "INPUT_FILE", input_file),
        patch.object(main, "OUTPUT_DIR", output_dir),
        patch.object(
            main,
            "process_lead",
            side_effect=[
                {
                    "company_name": "Postman",
                    "lead_score": 90
                },
                None,
                {
                    "company_name": "Supabase",
                    "lead_score": 85
                }
            ]
        ) as mock_process
    ):

        # Execute main application
        main.main()

        # Check processing count
        if mock_process.call_count == 3:
            print("PASS: All 3 companies were processed")
        else:
            print("FAIL: Not all companies were processed")

        # Check JSON output
        json_file = output_dir / "enriched_leads.json"

        if json_file.exists():

            with open(
                json_file,
                "r",
                encoding="utf-8"
            ) as file:

                results = json.load(file)

            successful_names = [
                item["company_name"]
                for item in results
            ]

            if successful_names == ["Postman", "Supabase"]:

                print(
                    "PASS: Successful companies saved correctly"
                )

                print(
                    "PASS: Failed company did not stop processing"
                )

            else:

                print(
                    "FAIL: Unexpected output records:",
                    successful_names
                )

        else:

            print("FAIL: JSON output was not generated")


print("\n========== TESTING COMPLETED ==========")
