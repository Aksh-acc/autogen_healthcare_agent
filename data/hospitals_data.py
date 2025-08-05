# data/hospitals_data.py
import pandas as pd

# Load hospital data from CSV
csv_path = r"C:\Users\modij\Medilcal_assistant\data\cleaned_hospital_directory.csv"  # Adjust path if neede

try:
    df = pd.read_csv(csv_path)
    # Renaming columns for uniformity (optional but helps avoid typos)
    df.rename(columns={
        "Location": "city",
        "Hospital_Name": "name",
        "Address_Original_First_Line": "address",
        "Telephone": "phone"
    }, inplace=True)
    hospital_data = df.to_dict(orient="records")
    print(f"✅ Loaded {len(hospital_data)} hospitals from CSV.")
except Exception as e:
    print(f"❌ Error loading hospital data: {e}")
    hospital_data = []
