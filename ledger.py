
# gst_genie/ledger.py
from datetime import datetime
from typing import Dict, Any
from storage import load_data, save_data

def update_ledgers(ledger_type: str, invoice: Dict, party: Dict, settings: Dict):
    """Update customer/supplier and tax ledgers"""
    data = load_data()

    # Get period for tax ledger
    period = invoice['date'][:7]  # YYYY-MM

    # Initialize ledgers if they don't exist
    if 'customers' not in data['ledgers']:
        data['ledgers']['customers'] = {}
    if 'suppliers' not in data['ledgers']:
        data['ledgers']['suppliers'] = {}
    if 'tax' not in data['ledgers']:
        data['ledgers']['tax'] = {}

    # Update party ledger
    party_key = 'customers' if ledger_type == 'sales' else 'suppliers'
    party_id = str(party['id'])

    if party_id not in data['ledgers'][party_key]:
        data['ledgers'][party_key][party_id] = []

    # Add entry to party ledger
    if ledger_type == 'sales':
        entry = {
            'date': invoice['date'],
            'document': invoice['inv_no'],
            'debit': invoice['grand_total'],
            'credit': 0.0,
            'description': 'Sales Invoice'
        }
    else:
        entry = {
            'date': invoice['date'],
            'document': invoice.get('bill_no', invoice.get('inv_no')),
            'debit': 0.0,
            'credit': invoice['grand_total'],
            'description': 'Purchase Bill'
        }

    data['ledgers'][party_key][party_id].append(entry)

    # Update tax ledger
    if period not in data['ledgers']['tax']:
        data['ledgers']['tax'][period] = {
            'sales': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0},
            'purchases': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0}
        }

    tax_breakup = invoice.get('tax_breakup', {})
    tax_category = 'sales' if ledger_type == 'sales' else 'purchases'

    for tax_type, amount in tax_breakup.items():
        if tax_type in data['ledgers']['tax'][period][tax_category]:
            data['ledgers']['tax'][period][tax_category][tax_type] += amount

    # Update ITC records
    from gst_engine import accumulate_itc, accumulate_output

    if ledger_type == 'purchase':
        accumulate_itc(period, tax_breakup)
    else:
        accumulate_output(period, tax_breakup)

    save_data(data)

def get_customer_ledger(customer_id: int) -> list:
    """Get ledger for a specific customer"""
    data = load_data()

    if str(customer_id) not in data['ledgers']['customers']:
        return []

    ledger = data['ledgers']['customers'][str(customer_id)]

    # Calculate running balance
    balance = 0.0
    for entry in ledger:
        balance += entry['debit'] - entry['credit']
        entry['balance'] = balance

    return ledger

def get_supplier_ledger(supplier_id: int) -> list:
    """Get ledger for a specific supplier"""
    data = load_data()

    if str(supplier_id) not in data['ledgers']['suppliers']:
        return []

    ledger = data['ledgers']['suppliers'][str(supplier_id)]

    # Calculate running balance
    balance = 0.0
    for entry in ledger:
        balance += entry['credit'] - entry['debit']  # Opposite of customer ledger
        entry['balance'] = balance

    return ledger
