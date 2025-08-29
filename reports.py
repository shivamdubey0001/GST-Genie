
# gst_genie/reports.py
from datetime import datetime
from rich.console import Console
from rich.table import Table
import csv
import os

from storage import load_data
from gst_engine import compute_monthly_setoff

console = Console()

def generate_monthly_report(period: str):
    """Generate monthly GST summary report"""
    data = load_data()

    # Find period in tax ledger
    if period not in data['ledgers']['tax']:
        console.print(f"[yellow]No data found for period {period}[/yellow]")
        return

    period_data = data['ledgers']['tax'][period]

    console.print(f"\n[bold]GST Summary for {period}:[/bold]")

    # Sales summary
    console.print("\n[bold]Sales:[/bold]")
    sales_table = Table(show_header=True, header_style="bold magenta")
    sales_table.add_column("Tax Type")
    sales_table.add_column("Amount")

    total_sales_tax = 0.0
    for tax_type, amount in period_data['sales'].items():
        sales_table.add_row(tax_type.upper(), f"₹{amount:.2f}")
        total_sales_tax += amount

    sales_table.add_row("Total", f"₹{total_sales_tax:.2f}")
    console.print(sales_table)

    # Purchases summary
    console.print("\n[bold]Purchases (ITC):[/bold]")
    purchases_table = Table(show_header=True, header_style="bold magenta")
    purchases_table.add_column("Tax Type")
    purchases_table.add_column("Amount")

    total_purchase_tax = 0.0
    for tax_type, amount in period_data['purchases'].items():
        purchases_table.add_row(tax_type.upper(), f"₹{amount:.2f}")
        total_purchase_tax += amount

    purchases_table.add_row("Total", f"₹{total_purchase_tax:.2f}")
    console.print(purchases_table)

    # Net payable calculation
    console.print("\n[bold]Net Payable:[/bold]")
    payable_table = Table(show_header=True, header_style="bold magenta")
    payable_table.add_column("Tax Type")
    payable_table.add_column("Output Tax")
    payable_table.add_column("Input Tax (ITC)")
    payable_table.add_column("Net Payable")

    net_payable = compute_monthly_setoff(period)

    for tax_type in ['cgst', 'sgst', 'igst']:
        output_tax = period_data['sales'].get(tax_type, 0.0)
        input_tax = period_data['purchases'].get(tax_type, 0.0)
        payable = net_payable['net_payable'].get(tax_type, 0.0) if net_payable else max(0, output_tax - input_tax)

        payable_table.add_row(
            tax_type.upper(),
            f"₹{output_tax:.2f}",
            f"₹{input_tax:.2f}",
            f"₹{payable:.2f}"
        )

    console.print(payable_table)

    # ITC carry forward
    if net_payable and any(net_payable['itc_carry_forward'].values()):
        console.print("\n[bold]ITC Carry Forward:[/bold]")
        carry_table = Table(show_header=True, header_style="bold magenta")
        carry_table.add_column("Tax Type")
        carry_table.add_column("Amount")

        for tax_type, amount in net_payable['itc_carry_forward'].items():
            if amount > 0:
                carry_table.add_row(tax_type.upper(), f"₹{amount:.2f}")

        console.print(carry_table)

def export_to_csv(period: str):
    """Export monthly report to CSV"""
    data = load_data()

    # Find period in tax ledger
    if period not in data['ledgers']['tax']:
        console.print(f"[yellow]No data found for period {period}[/yellow]")
        return

    period_data = data['ledgers']['tax'][period]

    # Create exports directory if it doesn't exist
    os.makedirs('exports', exist_ok=True)

    # Create CSV file
    filename = f"exports/gst_summary_{period}.csv"

    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)

        # Write header
        writer.writerow(['GST Summary', period])
        writer.writerow([])

        # Write sales data
        writer.writerow(['Sales'])
        writer.writerow(['Tax Type', 'Amount'])

        total_sales_tax = 0.0
        for tax_type, amount in period_data['sales'].items():
            writer.writerow([tax_type.upper(), amount])
            total_sales_tax += amount

        writer.writerow(['Total', total_sales_tax])
        writer.writerow([])

        # Write purchases data
        writer.writerow(['Purchases (ITC)'])
        writer.writerow(['Tax Type', 'Amount'])

        total_purchase_tax = 0.0
        for tax_type, amount in period_data['purchases'].items():
            writer.writerow([tax_type.upper(), amount])
            total_purchase_tax += amount

        writer.writerow(['Total', total_purchase_tax])
        writer.writerow([])

        # Net payable
        writer.writerow(['Net Payable'])
        writer.writerow(['Tax Type', 'Output Tax', 'Input Tax', 'Net Payable'])

        net_payable = compute_monthly_setoff(period)
        for tax_type in ['cgst', 'sgst', 'igst']:
            output_tax = period_data['sales'].get(tax_type, 0.0)
            input_tax = period_data['purchases'].get(tax_type, 0.0)
            payable = net_payable['net_payable'].get(tax_type, 0.0) if net_payable else max(0, output_tax - input_tax)
            writer.writerow([tax_type.upper(), output_tax, input_tax, payable])

    console.print(f"[green]Report exported to {filename}[/green]")
