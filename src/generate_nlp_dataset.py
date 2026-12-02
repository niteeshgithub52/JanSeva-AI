# ============================================================
# JANSEVA AI
# PHASE 6 - PART 1: NLP TRAINING DATASET GENERATION
# ============================================================

import random
from pathlib import Path

import pandas as pd

# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

random.seed(42)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_PATH = PROJECT_ROOT / "data" / "raw" / "nlp_training_dataset.csv"


# ============================================================
# 2. DEPARTMENT COMPLAINT TEMPLATES
# ============================================================

complaint_templates = {
    "Water Supply": [
        "There is no drinking water supply",
        "The water pipeline is leaking",
        "Tap water is contaminated",
        "Water pressure is extremely low",
        "The public water tank is damaged",
        "Water supply is irregular",
        "The borewell is not functioning",
        "Drinking water has a bad smell",
        "The water connection is blocked",
        "Water tanker service is unavailable",
        "The main water pipe has burst",
        "The water meter is not working",
        "The overhead water tank is overflowing",
        "Residents are receiving muddy water",
        "The public drinking water tap is broken",
    ],
    "Electricity": [
        "There is a frequent power outage",
        "Electricity supply has stopped",
        "The electric transformer is damaged",
        "The electricity bill is incorrect",
        "There are continuous voltage fluctuations",
        "An electric pole has fallen",
        "Electrical wires are hanging dangerously",
        "The power meter is not functioning",
        "There is a short circuit in the power line",
        "The electricity connection is delayed",
        "The transformer is producing sparks",
        "Power supply is available only for a few hours",
        "The electric cable is damaged",
        "The electricity meter reading is incorrect",
        "There is unusually low voltage",
    ],
    "Municipal Services": [
        "The road is full of potholes",
        "The streetlights are not working",
        "The public park is damaged",
        "The footpath needs repair",
        "The municipal road is damaged",
        "Illegal construction is blocking the road",
        "The public playground is unsafe",
        "The building permit application is delayed",
        "The municipal community hall is damaged",
        "The pedestrian walkway is broken",
        "The public garden requires maintenance",
        "The road divider is damaged",
        "The municipal parking area is poorly maintained",
        "The public market building needs repairs",
        "The street signboards are missing",
    ],
    "Healthcare": [
        "The government hospital has no doctors",
        "Medicines are unavailable at the hospital",
        "The ambulance service is delayed",
        "The primary health centre is closed",
        "The hospital equipment is not functioning",
        "The vaccination centre is unavailable",
        "Patients are waiting too long for treatment",
        "The government clinic has insufficient staff",
        "Medical test reports are delayed",
        "The hospital pharmacy is closed",
        "Emergency medical services are unavailable",
        "The public hospital has insufficient beds",
        "The health centre lacks essential medicines",
        "The maternity ward requires maintenance",
        "The government diagnostic centre is not operating",
    ],
    "Transport": [
        "The public bus service is unavailable",
        "The bus is arriving late every day",
        "The bus fare charged is incorrect",
        "The bus station requires maintenance",
        "The transport permit is delayed",
        "The public bus is overcrowded",
        "The driving licence application is pending",
        "The bus route has been cancelled",
        "The vehicle registration is delayed",
        "The bus ticket booking system is not working",
        "The public transport schedule is incorrect",
        "The bus shelter is damaged",
        "The government bus frequently breaks down",
        "The transport office is not processing applications",
        "The bus conductor is refusing to issue tickets",
    ],
    "Education": [
        "The government school has insufficient teachers",
        "The scholarship payment is delayed",
        "The school classroom is damaged",
        "Students have not received textbooks",
        "The school admission process is delayed",
        "The examination results are incorrect",
        "The school laboratory lacks equipment",
        "The government school library is closed",
        "The student certificate has not been issued",
        "The school has inadequate seating facilities",
        "The midday meal service is unavailable",
        "The school examination hall is damaged",
        "The college scholarship application is pending",
        "The school computer laboratory is not functioning",
        "The government school has no mathematics teacher",
    ],
    "Revenue Services": [
        "The income certificate application is pending",
        "The caste certificate has not been issued",
        "The land registration process is delayed",
        "The land ownership records are incorrect",
        "The property mutation application is pending",
        "The residence certificate is delayed",
        "The revenue office is not processing applications",
        "The land survey has not been completed",
        "The property tax assessment is incorrect",
        "The agricultural land records are missing",
        "The legal heir certificate is delayed",
        "The land boundary records are incorrect",
        "The revenue certificate contains incorrect details",
        "The land mutation request has been rejected",
        "The property ownership certificate is unavailable",
    ],
    "Sanitation": [
        "Garbage has not been collected",
        "The public drainage system is blocked",
        "Sewage is overflowing onto the street",
        "The public toilet is not clean",
        "Waste is being dumped illegally",
        "The garbage collection vehicle is unavailable",
        "The drainage canal requires cleaning",
        "The street is covered with accumulated waste",
        "The sewage pipeline is damaged",
        "The public dustbins are overflowing",
        "There is stagnant sewage near houses",
        "The waste disposal facility is not functioning",
        "The sanitation workers have not collected waste",
        "The open drain is producing a foul smell",
        "The public waste collection point needs cleaning",
    ],
}


# ============================================================
# 3. COMPLAINT TEXT VARIATIONS
# ============================================================

prefixes = [
    "",
    "I would like to report that ",
    "Please investigate because ",
    "Residents have complained that ",
    "We need assistance because ",
    "I am raising a complaint because ",
]


suffixes = [
    "",
    " in our area.",
    " since yesterday.",
    " for the past three days.",
    " and requires immediate attention.",
    " Please resolve this issue.",
    " This problem is affecting residents.",
    " Kindly take appropriate action.",
]


# ============================================================
# 4. GENERATE TRAINING RECORDS
# ============================================================


def generate_dataset():

    records = []

    record_number = 1

    for department, templates in complaint_templates.items():
        for template_number, template in enumerate(templates, start=1):
            # Each original complaint has its own group.
            # This helps prevent template leakage.

            template_group = (
                department.lower().replace(" ", "_")
                + "_"
                + str(template_number).zfill(2)
            )

            combinations = [
                (prefix, suffix) for prefix in prefixes for suffix in suffixes
            ]

            selected_combinations = random.sample(combinations, 20)

            for prefix, suffix in selected_combinations:
                if prefix:
                    complaint = prefix + template[0].lower() + template[1:] + suffix

                else:
                    complaint = template + suffix

                complaint = complaint.strip()

                records.append(
                    {
                        "Complaint_ID": (f"NLP{record_number:06d}"),
                        "Complaint": complaint,
                        "Department": department,
                        "Template_Group": template_group,
                    }
                )

                record_number += 1

    df = pd.DataFrame(records)

    # Remove exact duplicate complaint text

    df = df.drop_duplicates(subset=["Complaint"])

    # Shuffle all records

    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    return df


# ============================================================
# 5. VALIDATE THE DATASET
# ============================================================


def validate_dataset(df):

    print("\nDATA QUALITY REPORT")
    print("=" * 50)

    print("Total records:", len(df))

    print("Total departments:", df["Department"].nunique())

    print("Unique complaint templates:", df["Template_Group"].nunique())

    print("Duplicate complaints:", df["Complaint"].duplicated().sum())

    print("Missing values:", df.isnull().sum().sum())

    print("\nDepartment distribution:")

    print(df["Department"].value_counts())

    assert df["Department"].nunique() == 8

    assert df["Template_Group"].nunique() == 120

    assert len(df) == 2400

    assert df["Complaint"].duplicated().sum() == 0

    assert df.isnull().sum().sum() == 0

    print("\nDataset validation passed.")


# ============================================================
# 6. SAVE THE DATASET
# ============================================================


def save_dataset(df):

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nDataset saved at:")

    print(OUTPUT_PATH)


# ============================================================
# 7. MAIN FUNCTION
# ============================================================


def main():

    print("=" * 55)

    print("JANSEVA AI - NLP DATASET GENERATION")

    print("=" * 55)

    df = generate_dataset()

    validate_dataset(df)

    save_dataset(df)

    print("\nSample training records:")

    print(df.head().to_string(index=False))

    print("\nNLP DATASET GENERATION COMPLETED")


if __name__ == "__main__":
    main()
