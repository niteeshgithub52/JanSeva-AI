import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

##Create government departments
departments = [
    "Water Supply",
    "Electricity",
    "Municipal Services",
    "Healthcare",
    "Transport",
    "Education",
    "Revenue Services",
    "Sanitation",
]

print(departments)
##Create department-wise complaints
complaint_templates = {
    "Water Supply": [
        "Drinking water is not available in our area",
        "Water pipeline is leaking",
        "Contaminated water is being supplied",
        "Low water pressure in residential area",
        "Irregular drinking water supply",
    ],
    "Electricity": [
        "Frequent power cuts in our area",
        "Electricity transformer is damaged",
        "Incorrect electricity bill received",
        "Street lights are not working",
        "Delay in new electricity connection",
    ],
    "Municipal Services": [
        "Road is damaged and needs repair",
        "Potholes are causing traffic problems",
        "Illegal construction in residential area",
        "Public park requires maintenance",
        "Drainage infrastructure is damaged",
    ],
    "Healthcare": [
        "Medicines unavailable at government hospital",
        "Long waiting time at public hospital",
        "Doctors unavailable at health centre",
        "Medical equipment is not functioning",
        "Poor facilities at government hospital",
    ],
    "Transport": [
        "Public buses are frequently delayed",
        "Bus service unavailable in rural area",
        "Poor condition of public buses",
        "Bus stop requires maintenance",
        "Incorrect public transport fare charged",
    ],
    "Education": [
        "School infrastructure requires repair",
        "Teachers unavailable at government school",
        "Delay in scholarship payment",
        "Textbooks have not been distributed",
        "Classroom facilities are inadequate",
    ],
    "Revenue Services": [
        "Delay in issuing income certificate",
        "Land records require correction",
        "Delay in issuing caste certificate",
        "Property records are incorrect",
        "Revenue application is not processed",
    ],
    "Sanitation": [
        "Garbage is not collected regularly",
        "Public toilets are not maintained",
        "Drainage system is blocked",
        "Waste is dumped in residential area",
        "Street cleaning is not performed",
    ],
}
##Randomly select a department and complaint
department = random.choice(departments)

complaint = random.choice(complaint_templates[department])

print("Department:", department)
print("Complaint:", complaint)
##Create states and districts
locations = {
    "Andhra Pradesh": ["Anantapur", "Kurnool", "Guntur", "Visakhapatnam", "Chittoor"],
    "Telangana": ["Hyderabad", "Warangal", "Karimnagar", "Nizamabad", "Khammam"],
    "Karnataka": ["Bengaluru Urban", "Mysuru", "Belagavi", "Dharwad", "Shivamogga"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Salem", "Tiruchirappalli"],
    "Maharashtra": ["Pune", "Nagpur", "Thane", "Nashik", "Mumbai Suburban"],
}
##Select a random state and its corresponding district:
state = random.choice(list(locations.keys()))

district = random.choice(locations[state])

print("State:", state)
print("District:", district)
##Returns all dictionary keys (state names).
locations.keys()
list(locations.keys())
##Converts those keys into a list.
random.choice(list(locations.keys()))
##Selects one random state.
random.choice(locations[state])
##Create complaint status, priority and channel
statuses = ["Resolved", "Pending", "In Progress"]

priorities = ["Low", "Medium", "High", "Critical"]

channels = ["Web Portal", "Mobile App", "Helpline", "Email", "Walk-in"]
##Instead of selecting every status with equal probability, we will assign different probabilities.
status = random.choices(statuses, weights=[70, 20, 10], k=1)[0]

priority = random.choices(priorities, weights=[25, 45, 25, 5], k=1)[0]

channel = random.choice(channels)

print("Status:", status)
print("Priority:", priority)
print("Channel:", channel)
##Define dataset configuration
TOTAL_RECORDS = 1000

START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 12, 31)

OUTPUT_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "raw" / "citizen_grievances.csv"
)
from datetime import datetime


##Generate unique grievance IDs
def generate_grievance_id(record_number):
    return f"GRV{record_number:06d}"


##Generate random submission dates
def generate_submitted_date():

    total_days = (END_DATE - START_DATE).days

    random_days = random.randint(0, total_days)

    submitted_date = START_DATE + timedelta(days=random_days)

    return submitted_date


##Generate a complete citizen grievance
def generate_grievance(record_number):

    grievance_id = generate_grievance_id(record_number)

    department = random.choice(departments)

    complaint = random.choice(complaint_templates[department])

    state = random.choice(list(locations.keys()))

    district = random.choice(locations[state])

    submitted_date = generate_submitted_date()

    status = random.choices(statuses, weights=[70, 20, 10], k=1)[0]

    priority = random.choices(priorities, weights=[25, 45, 25, 5], k=1)[0]

    channel = random.choice(channels)

    resolved_date = None
    resolution_days = None
    satisfaction_rating = None

    if status == "Resolved":
        available_days = (END_DATE - submitted_date).days

        if available_days >= 1:
            resolution_days = random.randint(1, min(30, available_days))

            resolved_date = submitted_date + timedelta(days=resolution_days)

            satisfaction_rating = random.randint(1, 5)

        else:
            status = "Pending"

    return {
        "Grievance_ID": grievance_id,
        "Complaint": complaint,
        "Department": department,
        "State": state,
        "District": district,
        "Submitted_Date": submitted_date.strftime("%Y-%m-%d"),
        "Resolved_Date": (
            resolved_date.strftime("%Y-%m-%d") if resolved_date is not None else None
        ),
        "Status": status,
        "Priority": priority,
        "Resolution_Days": resolution_days,
        "Satisfaction_Rating": satisfaction_rating,
        "Channel": channel,
    }


##Generate 1,000 records
def generate_dataset():

    records = []

    for i in range(1, TOTAL_RECORDS + 1):
        grievance = generate_grievance(i)

        records.append(grievance)

    return records


##Convert the records into a CSV file
def main():

    records = generate_dataset()

    df = pd.DataFrame(records)

    df["Resolution_Days"] = df["Resolution_Days"].astype("Int64")

    df["Satisfaction_Rating"] = df["Satisfaction_Rating"].astype("Int64")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_PATH, index=False)

    print("Dataset generated successfully!")
    print("Total records:", len(df))
    print("Dataset shape:", df.shape)
    print("File saved at:", OUTPUT_PATH)

    print("\nFirst five records:")
    print(df.head())


if __name__ == "__main__":
    main()
