import json

# 1. Your patient dataset (wrapped cleanly in a Python list of dictionaries)
patient_data = [
    {
        "Regno": "2140001",
        "regDate": "20250101",
        "PatFname": "Ravi",
        "Age": "41",
        "Sex": "1",
        "Dfd": "20250101"
    },
    {
        "Regno": "2140002",
        "regDate": "20250101",
        "PatFname": "Kumar",
        "Age": "35",
        "Sex": "Male",
        "Dfd": "20250101"
    },
    {
        "Regno": "2140003",
        "regDate": "20250231",
        "PatFname": "",
        "Age": "150",
        "Sex": "9",
        "Dfd": "20250101"
    }
]

# 2. Clean up any accidental spaces around the strings
for record in patient_data:
    for key, value in record.items():
        if isinstance(value, str):
            record[key] = value.strip()

# 3. Save the structured data into a JSON file
filename = "patients.json"
with open(filename, "w", encoding="utf-8") as json_file:
    json.dump(patient_data, json_file, indent=4)

print(f"Success! Saved data to {filename}")
