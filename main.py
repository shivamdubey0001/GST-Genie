# main.py
import os
import json
from datetime import datetime
from rich.console import Console
from rich.prompt import Prompt, IntPrompt, FloatPrompt
from rich.table import Table
from rich import print as rprint

from models import Party, ItemLine, Invoice, Settings
from invoice_manager import create_invoice, list_invoices, find_invoice
from ledger import update_ledgers, get_customer_ledger, get_supplier_ledger
from reports import generate_monthly_report, export_to_csv
from storage import load_data, save_data

console = Console()

def main_menu():
    console.clear()
    console.rule("[bold blue]GST-Genie: Smart Accounting & GST Helper[/bold blue]")

    while True:
        console.print("\n[bold]Main Menu[/bold]")
        console.print("1. Create Sales Invoice")
        console.print("2. Create Purchase Bill")
        console.print("3. List/Find Invoices")
        console.print("4. Manage Parties (Customers/Suppliers)")
        console.print("5. View Reports")
        console.print("6. Settings")
        console.print("7. Exit")

        choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4", "5", "6", "7"])

        if choice == "1":
            create_sales_invoice()
        elif choice == "2":
            create_purchase_bill()
        elif choice == "3":
            list_find_invoices()
        elif choice == "4":
            manage_parties()
        elif choice == "5":
            view_reports()
        elif choice == "6":
            manage_settings()
        elif choice == "7":
            console.print("[green]Thank you for using GST-Genie![/green]")
            break

def create_sales_invoice():
    console.clear()
    console.rule("[bold blue]Create Sales Invoice[/bold blue]")

    data = load_data()

    # Select customer
    if not data['parties']['customers']:
        console.print("[red]No customers found. Please add customers first.[/red]")
        return

    console.print("\n[bold]Select Customer:[/bold]")
    for i, customer in enumerate(data['parties']['customers']):
        console.print(f"{i+1}. {customer['name']} ({customer.get('gstin', 'No GSTIN')})")

    cust_idx = IntPrompt.ask("Enter customer number", default=1) - 1

    if cust_idx < 0 or cust_idx >= len(data['parties']['customers']):
        console.print("[red]Invalid customer selection[/red]")
        return

    customer = data['parties']['customers'][cust_idx]
    settings = data['settings']

    # Create invoice
    invoice = create_invoice('sales', customer, settings)

    if invoice:
        # Update ledgers
        update_ledgers('sales', invoice, customer, settings)

        console.print(f"\n[green]Invoice created successfully![/green]")
        console.print(f"Invoice Number: {invoice['inv_no']}")
        console.print(f"Total Amount: ₹{invoice['grand_total']:.2f}")

        # Show tax breakdown
        if invoice['tax_breakup']:
            console.print("\n[bold]Tax Breakdown:[/bold]")
            for tax_type, amount in invoice['tax_breakup'].items():
                if amount > 0:
                    console.print(f"{tax_type}: ₹{amount:.2f}")

def create_purchase_bill():
    console.clear()
    console.rule("[bold blue]Create Purchase Bill[/bold blue]")

    data = load_data()

    # Select supplier
    if not data['parties']['suppliers']:
        console.print("[red]No suppliers found. Please add suppliers first.[/red]")
        return

    console.print("\n[bold]Select Supplier:[/bold]")
    for i, supplier in enumerate(data['parties']['suppliers']):
        console.print(f"{i+1}. {supplier['name']} ({supplier.get('gstin', 'No GSTIN')})")

    sup_idx = IntPrompt.ask("Enter supplier number", default=1) - 1

    if sup_idx < 0 or sup_idx >= len(data['parties']['suppliers']):
        console.print("[red]Invalid supplier selection[/red]")
        return

    supplier = data['parties']['suppliers'][sup_idx]
    settings = data['settings']

    # Create invoice
    invoice = create_invoice('purchase', supplier, settings)

    if invoice:
        # Update ledgers
        update_ledgers('purchase', invoice, supplier, settings)

        console.print(f"\n[green]Purchase bill created successfully![/green]")
        console.print(f"Bill Number: {invoice.get('bill_no', invoice.get('inv_no'))}")
        console.print(f"Total Amount: ₹{invoice['grand_total']:.2f}")

def list_find_invoices():
    console.clear()
    console.rule("[bold blue]List/Find Invoices[/bold blue]")

    data = load_data()

    console.print("\n1. View Sales Invoices")
    console.print("2. View Purchase Bills")
    console.print("3. Find Invoice by Number")

    choice = Prompt.ask("Select an option", choices=["1", "2", "3"])

    if choice == "1":
        list_invoices('sales')
    elif choice == "2":
        list_invoices('purchase')
    elif choice == "3":
        inv_no = Prompt.ask("Enter invoice number to find")
        find_invoice(inv_no)

def manage_parties():
    console.clear()
    console.rule("[bold blue]Manage Parties[/bold blue]")

    data = load_data()

    console.print("\n1. View Customers")
    console.print("2. Add Customer")
    console.print("3. View Suppliers")
    console.print("4. Add Supplier")
    console.print("5. View Customer Ledger")
    console.print("6. View Supplier Ledger")

    choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4", "5", "6"])

    if choice == "1":
        view_parties('customers')
    elif choice == "2":
        add_party('customers')
    elif choice == "3":
        view_parties('suppliers')
    elif choice == "4":
        add_party('suppliers')
    elif choice == "5":
        view_customer_ledger()
    elif choice == "6":
        view_supplier_ledger()

def view_parties(party_type):
    data = load_data()

    console.print(f"\n[bold]{party_type.title()}:[/bold]")

    if not data['parties'][party_type]:
        console.print(f"[yellow]No {party_type} found[/yellow]")
        return

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Name")
    table.add_column("GSTIN")
    table.add_column("State")
    table.add_column("Type" if party_type == 'customers' else "")

    for party in data['parties'][party_type]:
        table.add_row(
            party['name'],
            party.get('gstin', 'N/A'),
            party.get('state_code', 'N/A'),
            party.get('type', '') if party_type == 'customers' else ''
        )

    console.print(table)

def add_party(party_type):
    console.print(f"\n[bold]Add New {party_type.title()[:-1]}[/bold]")

    name = Prompt.ask("Name")
    gstin = Prompt.ask("GSTIN (leave blank if not available)", default="")
    state_code = Prompt.ask("State Code (2 digits)")

    party_data = {
        'id': len(load_data()['parties'][party_type]) + 1,
        'name': name,
        'state_code': state_code
    }

    if gstin:
        party_data['gstin'] = gstin

    if party_type == 'customers':
        customer_type = Prompt.ask("Type", choices=["B2B", "B2C"], default="B2B")
        party_data['type'] = customer_type

    data = load_data()
    data['parties'][party_type].append(party_data)
    save_data(data)

    console.print(f"[green]{party_type.title()[:-1]} added successfully![/green]")

def view_customer_ledger():
    data = load_data()

    if not data['parties']['customers']:
        console.print("[yellow]No customers found[/yellow]")
        return

    console.print("\n[bold]Select Customer:[/bold]")
    for i, customer in enumerate(data['parties']['customers']):
        console.print(f"{i+1}. {customer['name']}")

    cust_idx = IntPrompt.ask("Enter customer number", default=1) - 1

    if cust_idx < 0 or cust_idx >= len(data['parties']['customers']):
        console.print("[red]Invalid customer selection[/red]")
        return

    customer = data['parties']['customers'][cust_idx]
    ledger = get_customer_ledger(customer['id'])

    console.print(f"\n[bold]Ledger for {customer['name']}:[/bold]")

    if not ledger:
        console.print("[yellow]No transactions found[/yellow]")
        return

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Date")
    table.add_column("Document")
    table.add_column("Debit")
    table.add_column("Credit")
    table.add_column("Balance")

    for entry in ledger:
        table.add_row(
            entry['date'],
            entry['document'],
            f"₹{entry['debit']:.2f}" if entry['debit'] > 0 else "",
            f"₹{entry['credit']:.2f}" if entry['credit'] > 0 else "",
            f"₹{entry['balance']:.2f}"
        )

    console.print(table)

def view_supplier_ledger():
    data = load_data()

    if not data['parties']['suppliers']:
        console.print("[yellow]No suppliers found[/yellow]")
        return

    console.print("\n[bold]Select Supplier:[/bold]")
    for i, supplier in enumerate(data['parties']['suppliers']):
        console.print(f"{i+1}. {supplier['name']}")

    sup_idx = IntPrompt.ask("Enter supplier number", default=1) - 1

    if sup_idx < 0 or sup_idx >= len(data['parties']['suppliers']):
        console.print("[red]Invalid supplier selection[/red]")
        return

    supplier = data['parties']['suppliers'][sup_idx]
    ledger = get_supplier_ledger(supplier['id'])

    console.print(f"\n[bold]Ledger for {supplier['name']}:[/bold]")

    if not ledger:
        console.print("[yellow]No transactions found[/yellow]")
        return

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Date")
    table.add_column("Document")
    table.add_column("Debit")
    table.add_column("Credit")
    table.add_column("Balance")

    for entry in ledger:
        table.add_row(
            entry['date'],
            entry['document'],
            f"₹{entry['debit']:.2f}" if entry['debit'] > 0 else "",
            f"₹{entry['credit']:.2f}" if entry['credit'] > 0 else "",
            f"₹{entry['balance']:.2f}"
        )

    console.print(table)

def view_reports():
    console.clear()
    console.rule("[bold blue]Reports[/bold blue]")

    console.print("\n1. Monthly GST Summary")
    console.print("2. Export to CSV")

    choice = Prompt.ask("Select an option", choices=["1", "2"])

    if choice == "1":
        period = Prompt.ask("Enter period (YYYY-MM)", default=datetime.now().strftime("%Y-%m"))
        generate_monthly_report(period)
    elif choice == "2":
        period = Prompt.ask("Enter period (YYYY-MM)", default=datetime.now().strftime("%Y-%m"))
        export_to_csv(period)

def manage_settings():
    console.clear()
    console.rule("[bold blue]Settings[/bold blue]")

    data = load_data()
    settings = data['settings']

    console.print("\nCurrent Settings:")
    console.print(f"Organization: {settings['org_name']}")
    console.print(f"GSTIN: {settings['gstin']}")
    console.print(f"State Code: {settings['state_code']}")
    console.print(f"Address: {settings['address']}")
    console.print(f"Invoice Series: {settings['invoice_series']}")

    console.print("\n1. Update Settings")
    console.print("2. Back to Main Menu")

    choice = Prompt.ask("Select an option", choices=["1", "2"])

    if choice == "1":
        update_settings()

def update_settings():
    data = load_data()
    settings = data['settings']

    console.print("\n[bold]Update Settings (press Enter to keep current value)[/bold]")

    org_name = Prompt.ask("Organization Name", default=settings['org_name'])
    gstin = Prompt.ask("GSTIN", default=settings['gstin'])
    state_code = Prompt.ask("State Code", default=settings['state_code'])
    address = Prompt.ask("Address", default=settings['address'])
    invoice_series = Prompt.ask("Invoice Series", default=settings['invoice_series'])

    data['settings'] = {
        'org_name': org_name,
        'gstin': gstin,
        'state_code': state_code,
        'address': address,
        'round_rule': settings['round_rule'],
        'currency': settings['currency'],
        'invoice_series': invoice_series
    }

    save_data(data)
    console.print("[green]Settings updated successfully![/green]")

if __name__ == "__main__":
    # Initialize data directory and files if they don't exist
    os.makedirs('data', exist_ok=True)

    data_files = {
        'parties.json': {'customers': [], 'suppliers': []},
        'invoices.json': {'sales': [], 'purchases': []},
        'gst_rates.json': {'hsn': [
            {'code': '9403', 'desc': 'Wooden furniture', 'rate': 0.18},
            {'code': '9963', 'desc': 'Services of repair', 'rate': 0.12},
            {'code': '1001', 'desc': 'Wheat (exempt)', 'rate': 0.0}
        ]},
        'settings.json': {
            'org_name': 'Your Business Name',
            'gstin': '09ABCDE1234F1Z5',
            'state_code': '09',
            'address': 'Your City, State',
            'round_rule': 'nearest',
            'currency': 'INR',
            'invoice_series': 'INV-25-'
        },
        'itc.json': {'months': []},
        'ledgers.json': {'customers': {}, 'suppliers': {}, 'tax': {}}
    }

    for filename, default_data in data_files.items():
        filepath = os.path.join('data', filename)
        if not os.path.exists(filepath):
            with open(filepath, 'w') as f:
                json.dump(default_data, f, indent=2)

    main_menu()