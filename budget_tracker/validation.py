from datetime import datetime
from typing import Tuple, Optional

class InputValidator:
    """SR-02, PY-VAL-01: Input validation for all sources"""

    @staticmethod
    def validate_expense_input(amount_str) -> Tuple[bool, Optional[float], str]:
        """Validate amount it numeric and non-negative"""
        try:
            amount = float(amount_str)
            if amount <= 0:
                return False, None, "Amount cannot be negative"
            return True, amount, ""
        except ValueError:
            return False, None, "Invalid amount format"
        
    @staticmethod
    def validate_date(date_str: str) -> Tuple[bool, Optional[str], str]:
        """Validate date format YYYY-MM-DD"""
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True, date_str, ""
        except ValueError:
            return False, None, "Invalid date format. Use YYYY-MM-DD"
        
    @staticmethod
    def validate_category(category_str: str) -> Tuple[bool, str, str]:
        """Validate category is not empty"""
        category = category_str.strip()
        if not category:
            return False, None, "Category cannot be empty"
        return True, category, ""
    
    @staticmethod
    def validate_budget_target(target_str: str) -> Tuple[bool, Optional[float], str]:
        """SR-02 extension: Validate budget target > 0"""
        try:
            target = float(target_str)
            if target <= 0:
                return False, None, "Budget target must be greater than zero."
            return True, target, ""
        except ValueError:
            return False, None, "Invalid budget target format"