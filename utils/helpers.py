import json
from pathlib import Path

def load_json(file_path):
    """Load JSON file, return empty list if not found"""
    path = Path(file_path)
    if path.exists():
        with open(path, 'r') as f:
            return json.load(f)
    return []

def save_json(data, file_path):
    """Save data to JSON file"""
    path = Path(file_path)
    path.parent.mkdir(exist_ok=True)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def get_processed_awards():
    """Get all processed awards"""
    return load_json("data/processed_awards.json")

def get_award_sources():
    """Get all award sources"""
    return load_json("data/award_sources.json")
