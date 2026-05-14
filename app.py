import pdfplumber
import re
import json


# Extract text from PDF
def extract_text(pdf_path):

    text = ""

    with pdfplumber.open(pdf_path) as pdf:

        for page in pdf.pages:

            extracted = page.extract_text()

            if extracted:
                text += extracted + "\n"

    return text


# Extract important fields
def extract_fields(text):

    data = {
        "policy_number": "",
        "policyholder_name": "",
        "date": "",
        "location": "",
        "claim_type": "",
        "estimated_damage": ""
    }

    lines = text.split("\n")

    for line in lines:

        line = line.strip()

        # Policy Number
        if "POLICY NUMBER" in line.upper():

            match = re.search(
                r'POLICY NUMBER[:\s]*([A-Z0-9-]+)',
                line
            )

            if match:
                data["policy_number"] = (
                    match.group(1)
                )

        # Date of Loss
        if "DATE OF LOSS" in line.upper():

            date_match = re.search(
                r'(\d{2}/\d{2}/\d{4})',
                line
            )

            if date_match:
                data["date"] = (
                    date_match.group(1)
                )

        # Location of Loss
        if "LOCATION OF LOSS" in line.upper():

            location_match = re.search(
                r'LOCATION OF LOSS[:\s]*(.*)',
                line
            )

            if location_match:

                location_value = (
                    location_match.group(1)
                    .strip()
                )

                if (
                    location_value and
                    "DESCRIPTION" not in
                    location_value.upper()
                ):
                    data["location"] = (
                        location_value
                    )

        # Estimated Damage
        if "ESTIMATE AMOUNT" in line.upper():

            damage_match = re.search(
                r'(\d+[,\d]*)',
                line
            )

            if damage_match:
                data["estimated_damage"] = (
                    damage_match.group(1)
                )

    return data


# Validate mandatory fields
def validate_fields(data):

    mandatory_fields = [
        "policy_number",
        "date",
        "location"
    ]

    missing = []

    for field in mandatory_fields:

        if not data.get(field):
            missing.append(field)

    return missing


# Claim routing logic
def route_claim(data, missing, text):

    text = text.lower()

    # Missing fields
    if missing:

        return (
            "Manual Review",
            "Mandatory fields missing"
        )

    # Fraud keywords
    if (
        "fraud" in text or
        "staged" in text or
        "inconsistent" in text
    ):

        return (
            "Investigation Flag",
            "Fraud-related keywords detected"
        )

    # Fast-track routing
    try:

        damage = int(
            data["estimated_damage"]
            .replace(",", "")
        )

        if damage < 25000:

            return (
                "Fast-track",
                "Damage below threshold"
            )

    except:
        pass

    # Default routing
    return (
        "Standard Review",
        "Default routing"
    )


# Main Execution
pdf_path = "sample.pdf"

# Extract text
text = extract_text(pdf_path)

# Extract fields
extracted_fields = extract_fields(text)

# Validate fields
missing_fields = validate_fields(
    extracted_fields
)

# Routing
route, reason = route_claim(
    extracted_fields,
    missing_fields,
    text
)

# Final structured response
result = {

    "status": "success",

    "message":
        "Claim processed successfully",

    "data": {

        "extractedFields":
            extracted_fields,

        "missingFields":
            missing_fields,

        "recommendedRoute":
            route,

        "reasoning":
            reason
    }
}

# Print formatted JSON
print(
    json.dumps(
        result,
        indent=4
    )
)