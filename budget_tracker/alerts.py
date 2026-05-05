from typing import List, Dict, Tuple
from datetime import datetime, timedelta
from .models import Expense

class AlertEngine:
    """SR-09, PY-ALERT-01: Alert trigger rules"""
    def __init__(self, expenses: List[Expense], budget_target: float):
        self.expenses = expenses
        self.budget_target = budget_target

    def check_weekly_overspending(self) -> List[Tuple[Expense, str]]:
        """Alert when weekly spending exceeds 25% of the monthly budget target"""
        alerts = []
        if self.budget_target <= 0:
            return alerts

        weekly_threshold = self.budget_target * 0.25
        now = datetime.now()
        week_ago = now - timedelta(days=7)

        weekly_total = 0.0
        for expense in self.expenses:
                expense_date = datetime.strptime(expense.date, "%Y-%m-%d")
                if expense_date >= week_ago:
                    weekly_total += expense.amount

        if weekly_total > weekly_threshold:
            alert_msg = f"Weekly spending (${weekly_total:.2f}) exceeded the weekly threshold of ${weekly_threshold:.2f}."
            return [(None, alert_msg)]
        return []
    
    def check_large_purchase_alerts(self) -> List[Tuple[Expense, str]]:
        """Alert for any single expense that exceeds 20% of the monthly budget target"""
        alerts = []
        if self.budget_target <= 0:
            return alerts

        threshold = self.budget_target * 0.20
        
        for expense in self.expenses:
            if expense.amount > threshold:
                alert_msg = f"Large purchase alert: {expense.category} on {expense.date} for ${expense.amount:.2f} exceeds 20% of the monthly budget."
                alerts.append((expense, alert_msg))
        return alerts
        
    def get_all_alerts(self) -> List[Tuple[Expense, str]]:
        """Aggregate all alerts"""
        alerts = []
        alerts.extend(self.check_weekly_overspending())
        alerts.extend(self.check_large_purchase_alerts())
        return alerts