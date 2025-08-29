# gst_genie/gst_engine.py
from typing import Dict, Tuple
from storage import load_data

def get_rate(hsn_code: str) -> float:
    """Get GST rate for a given HSN code"""
    data = load_data()
    for item in data['gst_rates']['hsn']:
        if item['code'] == hsn_code:
            return item['rate']
    return 0.0  # Default to 0% if not found

def split_tax(seller_state: str, buyer_state: str, taxable_value: float, rate: float) -> Tuple[float, float, float]:
    """Calculate CGST, SGST, and IGST based on states and taxable value"""
    if seller_state == buyer_state:
        # Intra-state transaction
        tax_amount = taxable_value * rate
        cgst = sgst = tax_amount / 2
        igst = 0.0
    else:
        # Inter-state transaction
        cgst = sgst = 0.0
        igst = taxable_value * rate

    return cgst, sgst, igst

def compute_invoice_totals(invoice: Dict, seller_state: str) -> Dict:
    """Compute all totals for an invoice"""
    data = load_data()
    
    taxable_value = 0.0
    tax_breakup = {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0}
    
    # Get buyer state from place of supply
    buyer_state = invoice['place_of_supply']
    
    # Calculate line totals
    for line in invoice['lines']:
        line_total = (line['qty'] * line['unit_price']) - line['discount']
        taxable_value += line_total
        
        # Get GST rate
        rate = get_rate(line['hsn'])
        
        # Calculate taxes for this line
        cgst, sgst, igst = split_tax(seller_state, buyer_state, line_total, rate)
        
        tax_breakup['cgst'] += cgst
        tax_breakup['sgst'] += sgst
        tax_breakup['igst'] += igst
    
    # Add freight to taxable value
    taxable_value += invoice.get('freight', 0.0)
    
    # Calculate total tax
    total_tax = sum(tax_breakup.values())
    
    # Calculate grand total
    grand_total = taxable_value + total_tax + invoice.get('round_off', 0.0)
    
    return {
        'taxable_value': taxable_value,
        'tax_breakup': tax_breakup,
        'total_tax': total_tax,
        'grand_total': grand_total
    }

def accumulate_itc(period: str, tax_breakup: Dict):
    """Accumulate Input Tax Credit for purchases"""
    data = load_data()
    
    if 'months' not in data['itc']:
        data['itc']['months'] = []
    
    # Find or create period entry
    period_entry = None
    for month in data['itc']['months']:
        if month['period'] == period:
            period_entry = month
            break
    
    if not period_entry:
        period_entry = {
            'period': period,
            'itc_available': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0},
            'itc_utilized': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0}
        }
        data['itc']['months'].append(period_entry)
    
    # Add to available ITC
    for tax_type, amount in tax_breakup.items():
        if tax_type in period_entry['itc_available']:
            period_entry['itc_available'][tax_type] += amount
    
    save_data(data)

def accumulate_output(period: str, tax_breakup: Dict):
    """Accumulate output tax for sales"""
    # This is handled in ledger updates
    pass

def compute_monthly_setoff(period: str) -> Dict:
    """Compute monthly tax setoff and carry forward"""
    data = load_data()
    
    if period not in data['ledgers']['tax']:
        return None
    
    period_data = data['ledgers']['tax'][period]
    
    # Get ITC data for the period
    itc_data = None
    for month in data['itc']['months']:
        if month['period'] == period:
            itc_data = month
            break
    
    if not itc_data:
        itc_available = {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0}
    else:
        itc_available = itc_data['itc_available']
    
    net_payable = {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0}
    itc_carry_forward = {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0}
    
    # Calculate setoff for each tax type
    for tax_type in ['cgst', 'sgst', 'igst']:
        output_tax = period_data['sales'].get(tax_type, 0.0)
        input_tax = itc_available.get(tax_type, 0.0)
        
        if output_tax > input_tax:
            net_payable[tax_type] = output_tax - input_tax
        else:
            itc_carry_forward[tax_type] = input_tax - output_tax
    
    return {
        'net_payable': net_payable,
        'itc_carry_forward': itc_carry_forward
    }

def compute_invoice_totals(invoice: Dict, org_state: str) -> Dict:
    """Compute totals and tax breakdown for an invoice"""
    total_taxable = 0.0
    cgst_total = 0.0
    sgst_total = 0.0
    igst_total = 0.0

    for line in invoice['lines']:
        # Calculate taxable value for the line
        taxable_value = line['qty'] * line['unit_price'] - line['discount']
        total_taxable += taxable_value

        # Get GST rate
        rate = get_rate(line['hsn'])

        # Calculate taxes
        if not line['reverse_charge'] and rate > 0:
            cgst, sgst, igst = split_tax(org_state, invoice['place_of_supply'], taxable_value, rate)
            cgst_total += cgst
            sgst_total += sgst
            igst_total += igst

    # Add freight to taxable value (assuming freight is taxable at highest rate)
    if invoice.get('freight', 0) > 0:
        highest_rate = max([get_rate(line['hsn']) for line in invoice['lines']], default=0.0)
        freight_taxable = invoice['freight']

        if highest_rate > 0:
            cgst, sgst, igst = split_tax(org_state, invoice['place_of_supply'], freight_taxable, highest_rate)
            cgst_total += cgst
            sgst_total += sgst
            igst_total += igst

        total_taxable += freight_taxable

    # Calculate grand total
    grand_total = total_taxable + cgst_total + sgst_total + igst_total

    # Apply round off
    round_off = invoice.get('round_off', 0.0)
    grand_total += round_off

    return {
        'taxable_value': total_taxable,
        'cgst': cgst_total,
        'sgst': sgst_total,
        'igst': igst_total,
        'total_tax': cgst_total + sgst_total + igst_total,
        'grand_total': grand_total,
        'tax_breakup': {
            'CGST': cgst_total,
            'SGST': sgst_total,
            'IGST': igst_total
        }
    }

def accumulate_itc(period: str, purchase_totals: Dict) -> None:
    """Accumulate Input Tax Credit for a period"""
    data = load_data()

    # Find or create the period entry
    period_entry = None
    for i, month in enumerate(data['itc']['months']):
        if month['period'] == period:
            period_entry = i
            break

    if period_entry is None:
        # Create new period entry
        data['itc']['months'].append({
            'period': period,
            'input_tax': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0},
            'output_tax': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0},
            'net_payable': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0},
            'itc_carry_forward': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0}
        })
        period_entry = len(data['itc']['months']) - 1

    # Update input tax
    data['itc']['months'][period_entry]['input_tax']['cgst'] += purchase_totals.get('cgst', 0)
    data['itc']['months'][period_entry]['input_tax']['sgst'] += purchase_totals.get('sgst', 0)
    data['itc']['months'][period_entry]['input_tax']['igst'] += purchase_totals.get('igst', 0)

    save_data(data)

def accumulate_output(period: str, sales_totals: Dict) -> None:
    """Accumulate Output Tax for a period"""
    data = load_data()

    # Find or create the period entry
    period_entry = None
    for i, month in enumerate(data['itc']['months']):
        if month['period'] == period:
            period_entry = i
            break

    if period_entry is None:
        # Create new period entry
        data['itc']['months'].append({
            'period': period,
            'input_tax': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0},
            'output_tax': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0},
            'net_payable': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0},
            'itc_carry_forward': {'cgst': 0.0, 'sgst': 0.0, 'igst': 0.0}
        })
        period_entry = len(data['itc']['months']) - 1

    # Update output tax
    data['itc']['months'][period_entry]['output_tax']['cgst'] += sales_totals.get('cgst', 0)
    data['itc']['months'][period_entry]['output_tax']['sgst'] += sales_totals.get('sgst', 0)
    data['itc']['months'][period_entry]['output_tax']['igst'] += sales_totals.get('igst', 0)

    save_data(data)

def compute_monthly_setoff(period: str) -> Dict:
    """Compute net payable and ITC carry forward for a period"""
    data = load_data()

    # Find the period entry
    period_entry = None
    for i, month in enumerate(data['itc']['months']):
        if month['period'] == period:
            period_entry = i
            break

    if period_entry is None:
        return {}

    month_data = data['itc']['months'][period_entry]

    # Calculate net payable and carry forward
    net_payable = {}
    itc_carry_forward = {}

    for tax_type in ['cgst', 'sgst', 'igst']:
        output_tax = month_data['output_tax'][tax_type]
        input_tax = month_data['input_tax'][tax_type]

        if output_tax > input_tax:
            net_payable[tax_type] = output_tax - input_tax
            itc_carry_forward[tax_type] = 0.0
        else:
            net_payable[tax_type] = 0.0
            itc_carry_forward[tax_type] = input_tax - output_tax

    # Update the period entry
    data['itc']['months'][period_entry]['net_payable'] = net_payable
    data['itc']['months'][period_entry]['itc_carry_forward'] = itc_carry_forward

    save_data(data)

    return {
        'net_payable': net_payable,
        'itc_carry_forward': itc_carry_forward
    }