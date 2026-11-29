"""Fetch NASA FIRMS active fire CSV, convert to JSON, save locally."""

import csv                      # standard library: no install needed
import io
import json
from datetime import datetime
from pathlib import Path

import requests                 # third-party: install with  pip install requests

FIRMS_URL = "https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/MODIS_C6_1_Europe_24h.csv"
OUTPUT_DIR = Path("C:/Users/richard/de_labs/python/firms-py")


def fetch_csv(url):
    """Download the CSV and return it as text."""
    # TODO 1: call requests.get(url, timeout=30) and store the result in a variable called response
    # TODO 2: call response.raise_for_status() - raises an error on 404/500 instead of carrying on silently
    # TODO 3: return the response's text (the attribute is .text)
    pass  # delete this line once you've written the code above


def csv_to_records(csv_text):
    """Turn CSV text into a list of dicts, one dict per row."""
    reader = csv.DictReader(io.StringIO(csv_text))
    # DictReader yields each row as a dict: {"latitude": "51.2", "longitude": "-1.3", ...}
    # TODO 4: turn reader into a list and return it (one built-in function call)
    pass  # delete this line once you've written the code above


def save_json(records, output_dir):
    """Write records to a timestamped JSON file and return its path."""
    output_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = output_dir / f"firms_{timestamp}.json"      # pathlib uses / to join paths
    # TODO 5: open path for writing:   with open(path, "w") as f:
    # TODO 6: inside the with block:    json.dump(records, f, indent=2)
    # TODO 7: return path (after the with block, back at this indentation level)
    pass  # delete this line once you've written the code above


def main():
    csv_text = fetch_csv(FIRMS_URL)
    records = csv_to_records(csv_text)
    path = save_json(records, OUTPUT_DIR)
    print(f"Saved {len(records)} records to {path}")


if __name__ == "__main__":
    main()