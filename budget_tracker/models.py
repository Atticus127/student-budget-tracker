from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional

@dataclass
class Expense:
    date: str
    amount: float
    category: str
    note: str = ""

    def to_csv_row(self) -> str:
        return f"{self.date},{self.amount},{self.category},{self.note}\n"
    
    @classmethod
    def from_csv_row(cls, row: list[str]) -> Optional['Expense']:
        """Parse CSV row with validation"""
        try:
            if len(row) < 3:
                return None
                raise ValueError("CSV row does not have enough fields")
            date = row[0].strip()
            amount = float(row[1].strip())
            category = row[2].strip()
            note = row[3].strip() if len(row) > 3 else ""
            datetime.strptime(date, "%Y-%m-%d")  # Validate date format
            if amount < 0:
                return None
            if not category:
                return None # Validate amount
            return cls(date=date, amount=amount, category=category, note=note)
        except (ValueError, IndexError):
            print(f"Error parsing CSV row: {row}")
            return None