"""Fetch NASA FIRMS active fire CSV, convert to JSON, save locally."""

import csv                      # standard library: no install needed
import io
import json
from datetime import datetime
from pathlib import Path

import requests                 # third-party: install with  pip install requests

FIRMS_URL = "https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/MODIS_C6_1_Europe_24h.csv"
OUTPUT_DIR = Path("output")
RAW_DIR = Path("raw")
NUMERIC_FIELDS = {"latitude", "longitude", "brightness", "scan", "track", "bright_t31", "frp"}


def fetch_csv(url):
    """Download the CSV and return it as text."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.text

def save_csv(csv_text, output_dir, timestamp):
    """write RAW CSV file to timestamped file and return path."""
    output_dir.mkdir(exist_ok=True)
    path = output_dir / f"firms_{timestamp}.csv"     # uses the value passed in
    with open(path, "w", encoding="utf-8") as f:
        f.write(csv_text)
    return path


def csv_to_records(csv_text):
    """Turn CSV text into a list of dicts, converting numeric fields to float."""
    reader = csv.DictReader(io.StringIO(csv_text))
    # below code converts str numeric to floats
    records = []
    for row in reader:                  # runs once per row
        for field in NUMERIC_FIELDS:    # runs once per field, for each row
            row[field] = float(row[field])     # convert one field
        records.append(row)             # back at the outer level: once per row, after ALL its fields are converted
    return records
    

def save_json(records, output_dir, timestamp):
    """Write records to a timestamped JSON file and return its path."""
    output_dir.mkdir(exist_ok=True)
    path = output_dir / f"firms_{timestamp}.json"      # pathlib uses / to join paths
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    return path
   

def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")    # generated once
    csv_text = fetch_csv(FIRMS_URL)
    path = save_csv(csv_text, RAW_DIR, timestamp)
    records = csv_to_records(csv_text)
    path = save_json(records, OUTPUT_DIR, timestamp)
    print(f"Saved {len(records)} records to {path}")


if __name__ == "__main__":
    main()