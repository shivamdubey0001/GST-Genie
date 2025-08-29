# gst_genie/storage.py
import json
import os
from typing import Dict, Any

def load_data() -> Dict[str, Any]:
    """Load all data from JSON files"""
    data = {}

    files = {
        'parties': 'data/parties.json',
        'invoices': 'data/invoices.json',
        'gst_rates': 'data/gst_rates.json',
        'settings': 'data/settings.json',
        'itc': 'data/itc.json',
        'ledgers': 'data/ledgers.json'
    }

    for key, filename in files.items():
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                data[key] = json.load(f)
        else:
            data[key] = {}

    return data

def save_data(data: Dict[str, Any]) -> None:
    """Save all data to JSON files"""
    files = {
        'parties': 'data/parties.json',
        'invoices': 'data/invoices.json',
        'gst_rates': 'data/gst_rates.json',
        'settings': 'data/settings.json',
        'itc': 'data/itc.json',
        'ledgers': 'data/ledgers.json'
    }

    for key, filename in files.items():
        if key in data:
            with open(filename, 'w') as f:
                json.dump(data[key], f, indent=2)