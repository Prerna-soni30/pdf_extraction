import pymupdf
import pdfplumber
import json
import re

from pathlib import Path


# ==========================================
# FUNCTION 1: PDF TEXT EXTRACTION
# ==========================================

def extract_pdf(file_path):

    extracted_data = []

    with pymupdf.open(file_path) as document:

        for page_number, page in enumerate(document):

            text = page.get_text("text")

            extracted_data.append({
                "page_number": page_number + 1,
                "content": text
            })

    return extracted_data


# ==========================================
# FUNCTION 2: STRUCTURED FACILITY DATA PARSING
# ==========================================

def parse_facility_data(pages):

    facilities = []

    current_county = None

    counties = {
        "Addison County",
        "Bennington",
        "Caledonia",
        "Chittenden",
        "Essex",
        "Franklin",
        "Grand Isle",
        "Lamoille",
        "Orange",
        "Orleans",
        "Rutland",
        "Washington",
        "Windham",
        "Windsor"
    }

    # Regular expressions
    zip_pattern = re.compile(r"^\d{5}$")

    phone_pattern = re.compile(r"^\d{3}-\d{3}-\d{4}$")

    for page in pages:

        lines = page["content"].splitlines()

        # Remove empty lines and Blank values
        cleaned_lines = [
            line.strip()
            for line in lines
            if line.strip() and line.strip().lower() != "blank"
        ]

        i = 0

        while i < len(cleaned_lines):

            line = cleaned_lines[i]

            # Skip PDF headings
            if line in {
                "Home Health Agencies by County",
                "Facility Name",
                "Facility Physical Address",
                "Facility Physical Town",
                "Facility",
                "Physical Zip Phone Number",
                "Fax Number"
            }:

                i += 1
                continue

            # Identify county
            if line in counties:

                current_county = line

                i += 1
                continue

            # Skip counties without facilities
            if line == "No Home Health Agencies for this county":

                i += 1
                continue

            # Check whether the next six lines form a facility record
            if (
                i + 5 < len(cleaned_lines)
                and zip_pattern.match(cleaned_lines[i + 3])
                and phone_pattern.match(cleaned_lines[i + 4])
                and phone_pattern.match(cleaned_lines[i + 5])
            ):

                facility = {

                    "county_name": current_county,

                    "facility_name": cleaned_lines[i],

                    "facility_physical_address": cleaned_lines[i + 1],

                    "facility_physical_town": cleaned_lines[i + 2],

                    "facility_physical_zip": cleaned_lines[i + 3],

                    "phone_number": cleaned_lines[i + 4],

                    "fax_number": cleaned_lines[i + 5]

                }

                facilities.append(facility)

                # Move to the next record
                i += 6

            else:

                i += 1

    return facilities


# ==========================================
# FUNCTION 3: EXCEL EXTRACTION
# We will implement this later
# ==========================================

def extract_excel(file_path):

    pass


# ==========================================
# MAIN DOCUMENT PROCESSING FUNCTION
# ==========================================

def process_document(file_path):

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":

        raw_data = extract_pdf(file_path)

        structured_data = parse_facility_data(raw_data)

        return structured_data

    elif extension in [".xlsx", ".xls"]:

        return extract_excel(file_path)

    else:

        raise ValueError(
            f"Unsupported file format: {extension}"
        )


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    # Project directory
    BASE_DIR = Path(__file__).resolve().parent

    # Input PDF path
    file_path = BASE_DIR / "input" / "home_health_list_by_county_0.pdf"

    # Output directory
    output_folder = BASE_DIR / "output"

    output_folder.mkdir(parents=True, exist_ok=True)

    # Process document
    structured_data = process_document(file_path)

    # Output JSON file
    output_file = output_folder / "facilities.json"

    # Save structured data
    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            structured_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Display results
    print("----------------------------------")

    print("Document Extraction Completed!")

    print("Total facilities extracted:", len(structured_data))

    print("Output file:", output_file)

    print("----------------------------------")