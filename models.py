# models.py
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime

@dataclass
class Party:
    id: int
    name: str
    state_code: str
    gstin: Optional[str] = None
    type: Optional[str] = None  # For customers: B2B or B2C

@dataclass
class ItemLine:
    hsn: str
    desc: str
    qty: float
    unit_price: float
    discount: float = 0.0
    reverse_charge: bool = False

@dataclass
class Invoice:
    inv_no: str
    date: str
    party_id: int
    place_of_supply: str
    lines: List[ItemLine]
    freight: float = 0.0
    round_off: float = 0.0
    total_amount: float = 0.0
    tax_breakup: Optional[Dict[str, float]] = None

@dataclass
class Settings:
    org_name: str
    gstin: str
    state_code: str
    address: str
    round_rule: str
    currency: str
    invoice_series: str
# gst_genie/models.py
from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime

@dataclass
class Party:
    id: int
    name: str
    gstin: Optional[str] = None
    state_code: str = ""
    type: str = "B2B"  # For customers: B2B or B2C
    address: str = ""

@dataclass
class ItemLine:
    hsn: str
    desc: str
    qty: float
    unit_price: float
    discount: float = 0.0
    reverse_charge: bool = False

@dataclass
class Invoice:
    inv_no: str
    date: str
    customer_id: Optional[int] = None
    supplier_id: Optional[int] = None
    place_of_supply: str = ""
    lines: List[ItemLine] = None
    freight: float = 0.0
    round_off: float = 0.0
    taxable_value: float = 0.0
    tax_breakup: Dict[str, float] = None
    grand_total: float = 0.0

    def __post_init__(self):
        if self.lines is None:
            self.lines = []
        if self.tax_breakup is None:
            self.tax_breakup = {}

@dataclass
class Settings:
    org_name: str
    gstin: str
    state_code: str
    address: str
    round_rule: str = "nearest"
    currency: str = "INR"
    invoice_series: str = "INV-25-"
