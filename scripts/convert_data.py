import csv
import json
import sys
from pathlib import Path

def csv_to_jsonl(csv_path: str, jsonl_path: str):
    with open(csv_path, newline="", encoding="utf-8") as f_in, open(jsonl_path, "w", encoding="utf-8") as f_out:
        reader = csv.DictReader(f_in)
        for row in reader:
            record = {
                "id": row["id"],
                "post_content": row["post_content"],
                "expected": {
                    "tone": row["tone"],
                    "intent": row["intent"],
                    "communication_style": row["communication_style"],
                },
            }
            f_out.write(json.dumps(record) + "\n")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python scripts/convert_data.py input.csv output.jsonl")
        sys.exit(1)
    csv_to_jsonl(sys.argv[1], sys.argv[2])