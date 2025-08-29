# GST-Genie – Smart Accounting & GST Helper (CLI)

Hey friends! I'm Shivam Dubey, and I built this simple CLI tool to help students and small businesses understand GST calculations, invoicing, and basic accounting. If you're confused about CGST/SGST/IGST or how ITC works, this tool might help you learn!

## What Problem Does This Solve?

Students and small business owners often get confused with:
- Creating proper invoices with correct GST calculations
- Understanding when to use CGST+SGST vs IGST
- Managing ITC (Input Tax Credit) tracking
- Keeping basic ledgers and monthly summaries
- GST rules for intra-state vs inter-state transactions

Most existing tools are either too heavy, expensive, or complicated. So I made this simple command-line tool that gives clear, step-by-step calculations you can actually understand and learn from.

## How It Works

### GST Calculation Logic (Simple!)
- **Intra-state sale** (same state): Tax splits equally into CGST + SGST
- **Inter-state sale** (different states): Full tax becomes IGST
- **ITC**: Tax you paid on purchases can be used to reduce tax you owe on sales
- **Monthly Summary**: Shows how much tax you need to pay or carry forward

### What You Can Do
1. **Create Sales Invoices** - Add items, it calculates GST automatically
2. **Create Purchase Bills** - Track your input tax for ITC
3. **View Ledgers** - See customer/supplier balances
4. **Monthly Reports** - GST summary with tax payable/refundable
5. **Export Data** - Save reports as CSV files

## Quick Start

### Installation
```bash
# Clone or download the project
cd gst-genie
pip install -r requirements.txt
python main.py
```

### First Time Setup
1. Run `python main.py`
2. Go to Settings and update your business details
3. Add some customers and suppliers in "Manage Parties"
4. Start creating invoices!

## File Structure

```
gst_genie/
├── main.py              # Main menu and user interface
├── models.py            # Data structures for invoices and parties
├── gst_engine.py        # Core GST calculation logic
├── invoice_manager.py   # Create and manage invoices
├── ledger.py           # Customer/supplier account tracking
├── reports.py          # Monthly reports and CSV exports
├── storage.py          # Handle JSON file operations
├── data/               # All your data stored here
│   ├── parties.json    # Customers and suppliers
│   ├── invoices.json   # Sales and purchase records
│   ├── gst_rates.json  # Tax rates for different items
│   ├── settings.json   # Your business information
│   └── itc.json       # Monthly ITC calculations
└── README.md
```

## Sample Data Included

The tool comes with some sample HSN codes and tax rates:
- Wooden furniture (18% GST)
- Repair services (12% GST)  
- Wheat (0% - exempt)

You can add more items and rates as needed.

## Example Usage

### Creating a Sales Invoice
1. Select "Create Sales Invoice"
2. Choose customer from your list
3. Add items with quantity and price
4. Tool automatically calculates CGST/SGST or IGST based on states
5. Shows you the tax breakdown clearly

### Monthly Report
1. Select "View Reports" → "Monthly GST Summary"
2. Enter month (like 2025-08)
3. See your sales vs purchases, output tax vs input tax
4. Know exactly how much GST to pay or carry forward

## Learning Features

- **Clear Tax Breakdown**: Every calculation shows you CGST, SGST, IGST separately
- **State-wise Logic**: Understand why intra-state vs inter-state matters
- **ITC Tracking**: See how input tax credits work month by month
- **Audit Trail**: All invoices and calculations are saved and traceable

## Important Notes

⚠️ **This is for learning purposes!** 
- GST rates and rules change frequently
- Always verify current rates from official GST portal
- Don't use this for actual tax filing without professional advice
- If you find any bugs, sorry friends - I'm still learning too!

## Tech Stack

Built with:
- Python 3.7+
- Rich library for nice CLI interface
- JSON files for simple data storage
- Pydantic for data validation

## Future Ideas

Maybe later I'll add:
- PDF invoice generation
- SQLite database instead of JSON
- Web interface using Streamlit
- Integration with GST portal APIs

## Credits

Built by Shivam Dubey with help from DeepSeek.ai for coding assistance and learning. This project helped me understand GST better, hope it helps you too!

## Contributing

Found a bug or want to add features? Feel free to:
1. Fork the project
2. Make your changes
3. Test thoroughly
4. Submit a pull request

Just remember - keep it simple and educational!

## License

Feel free to use this for learning and non-commercial purposes. If you're making money from it, consider giving credit or contributing back to the project.

---

**Happy Learning!** 📚💡

If this tool helped you understand GST better, give it a star and share with other students and small business friends!

---
*Made with ❤️ by Shivam Dubey | Learning never stops!*