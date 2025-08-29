# gst_genie/invoice_manager.py
from datetime import datetime
from typing import Dict
from rich.console import Console
from rich.prompt import Prompt, IntPrompt, FloatPrompt
from rich.table import Table

from storage import load_data, save_data
from gst_engine import compute_invoice_totals

console = Console()

def create_invoice(invoice_type: str, party: Dict, settings: Dict) -> Dict:
    """Create a new invoice (sales or purchase)"""
    console.print(f"\n[bold]Creating {invoice_type.capitalize()} Invoice[/bold]")

    # Get next invoice number
    data = load_data()
    invoices = data['invoices'][invoice_type + 's']  # sales or purchases

    if invoice_type == 'sales':
        inv_no = f"{settings['invoice_series']}{len(invoices) + 1:04d}"
    else:
        inv_no = Prompt.ask("Enter bill number")

    date = Prompt.ask("Enter date (YYYY-MM-DD)", default=datetime.now().strftime("%Y-%m-%d"))

    # Get place of supply
    if invoice_type == 'sales':
        place_of_supply = party.get('state_code', settings['state_code'])
    else:
        place_of_supply = settings['state_code']  # For purchases, place of supply is our state

    # Add items
    lines = []
    while True:
        console.print("\n[bold]Add Item[/bold]")

        # Show available HSN codes
        console.print("Available HSN/SAC codes:")
        hsn_table = Table(show_header=True, header_style="bold magenta")
        hsn_table.add_column("Code")
        hsn_table.add_column("Description")
        hsn_table.add_column("Rate")

        for item in data['gst_rates']['hsn']:
            hsn_table.add_row(
                item['code'],
                item['desc'],
                f"{item['rate'] * 100:.0f}%"
            )

        console.print(hsn_table)

        hsn = Prompt.ask("Enter HSN/SAC code")
        desc = Prompt.ask("Enter description")
        qty = FloatPrompt.ask("Enter quantity", default=1.0)
        unit_price = FloatPrompt.ask("Enter unit price")
        discount = FloatPrompt.ask("Enter discount", default=0.0)

        reverse_charge = False
        if invoice_type == 'purchase':
            reverse_charge = Prompt.ask("Reverse charge? (y/n)", choices=["y", "n"], default="n") == "y"

        lines.append({
            'hsn': hsn,
            'desc': desc,
            'qty': qty,
            'unit_price': unit_price,
            'discount': discount,
            'reverse_charge': reverse_charge
        })

        add_more = Prompt.ask("Add another item? (y/n)", choices=["y", "n"], default="n")
        if add_more != "y":
            break

    # Add freight and round off
    freight = FloatPrompt.ask("Enter freight charges", default=0.0)
    round_off = FloatPrompt.ask("Enter round off", default=0.0)

    # Create invoice object
    invoice = {
        'inv_no' if invoice_type == 'sales' else 'bill_no': inv_no,
        'date': date,
        'customer_id' if invoice_type == 'sales' else 'supplier_id': party['id'],
        'place_of_supply': place_of_supply,
        'lines': lines,
        'freight': freight,
        'round_off': round_off
    }

    # Calculate totals
    totals = compute_invoice_totals(invoice, settings['state_code'])
    invoice.update(totals)

    # Save invoice
    invoices.append(invoice)
    save_data(data)

    return invoice

def list_invoices(invoice_type: str):
    """List all invoices of a given type"""
    data = load_data()
    invoices = data['invoices'][invoice_type]

    if not invoices:
        console.print(f"[yellow]No {invoice_type} invoices found[/yellow]")
        return

    console.print(f"\n[bold]{invoice_type.title()} Invoices:[/bold]")

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Invoice No" if invoice_type == 'sales' else "Bill No")
    table.add_column("Date")
    table.add_column("Party ID")
    table.add_column("Amount")

    for invoice in invoices:
        party_id = invoice.get('customer_id', invoice.get('supplier_id', 'N/A'))
        table.add_row(
            invoice.get('inv_no', invoice.get('bill_no', 'N/A')),
            invoice['date'],
            str(party_id),
            f"₹{invoice.get('grand_total', 0):.2f}"
        )

    console.print(table)

def find_invoice(inv_no: str):
    """Find and display an invoice by number"""
    data = load_data()

    # Search in sales invoices
    for invoice in data['invoices']['sales']:
        if invoice.get('inv_no') == inv_no:
            display_invoice(invoice, 'sales')
            return

    # Search in purchase invoices
    for invoice in data['invoices']['purchases']:
        if invoice.get('bill_no') == inv_no:
            display_invoice(invoice, 'purchase')
            return

    console.print("[red]Invoice not found[/red]")

def display_invoice(invoice: Dict, invoice_type: str):
    """Display an invoice in a formatted way"""
    console.print(f"\n[bold]{invoice_type.title()} Invoice:[/bold]")
    console.print(f"Invoice No: {invoice.get('inv_no', invoice.get('bill_no', 'N/A'))}")
    console.print(f"Date: {invoice['date']}")

    # Get party details
    data = load_data()
    party_id = invoice.get('customer_id', invoice.get('supplier_id'))
    party_type = 'customers' if invoice_type == 'sales' else 'suppliers'

    party = None
    for p in data['parties'][party_type]:
        if p['id'] == party_id:
            party = p
            break

    if party:
        console.print(f"Party: {party['name']}")
        if party.get('gstin'):
            console.print(f"GSTIN: {party['gstin']}")

    console.print("\n[bold]Items:[/bold]")
    items_table = Table(show_header=True, header_style="bold magenta")
    items_table.add_column("HSN")
    items_table.add_column("Description")
    items_table.add_column("Qty")
    items_table.add_column("Price")
    items_table.add_column("Discount")
    items_table.add_column("Amount")

    for line in invoice['lines']:
        amount = line['qty'] * line['unit_price'] - line['discount']
        items_table.add_row(
            line['hsn'],
            line['desc'],
            str(line['qty']),
            f"₹{line['unit_price']:.2f}",
            f"₹{line['discount']:.2f}",
            f"₹{amount:.2f}"
        )

    console.print(items_table)

    console.print("\n[bold]Totals:[/bold]")
    console.print(f"Taxable Value: ₹{invoice.get('taxable_value', 0):.2f}")

    if invoice.get('tax_breakup'):
        for tax_type, amount in invoice['tax_breakup'].items():
            if amount > 0:
                console.print(f"{tax_type}: ₹{amount:.2f}")

    console.print(f"Grand Total: ₹{invoice.get('grand_total', 0):.2f}")