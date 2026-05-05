from typing import Dict, List, Tuple
from datetime import datetime, timedelta
from unicodedata import category
from .models import Expense

class ReportGenerator:
    """SR-07, SR-08, SR-10, SR-11: Generate reports and summaries"""

    def __init__(self, expenses: List[Expense], budget_target: float):
        self.expenses = expenses
        self.budget_target = budget_target

    def generate_weekly_summary(self) -> str:
        """SR-08, PY-OUT-01: Generate weekly summary report"""
        now = datetime.now()
        week_ago = now - timedelta(days=7)

        total = 0.0
        categories: Dict[str, float] = {}
        
        for expense in self.expenses:
            expense_date = datetime.strptime(expense.date, "%Y-%m-%d")
            if expense_date >= week_ago:
                total += expense.amount
                categories[expense.category] = categories.get(expense.category, 0.0) + expense.amount

        output = []
        output.append("=" * 50)
        output.append("Weekly summary: Total spending for the past week")
        output.append("=" * 50)
        output.append(f"Total spent: ${total:.2f}")
        if self.budget_target > 0:
            weekly_budget = self.budget_target * 0.25
            percent = (total / self.budget_target) * 100 if weekly_budget > 0 else 0
            output.append(f"Weekly budget threshold (25% of monthly target): ${weekly_budget:.2f}")
            output.append(f"Percentage of monthly budget spent this week: {percent:.1f}%")
        output.append("-" * 50)
        output.append("Breakdown by category:")
        for cat, amt in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            output.append(f"- {cat}: ${amt:.2f}")
        output.append("=" * 50)

        return "\n".join(output)
    def generate_category_breakdown(self) -> str:
        """SR-08, PY-OUT-02: Generate category breakdown report"""
        categories: Dict[str, float] = {}
        total = 0.0

        for expense in self.expenses:
            categories[expense.category] = categories.get(expense.category, 0) + expense.amount
            total += expense.amount

        output = []
        output.append("=" * 50)
        output.append("Category Breakdown Report")
        output.append("=" * 50)
        output.append(f"{'Category':<20} {'Spent':<12} {'% of Total':<12}")
        output.append("-" * 50)
        for cat, amt in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            percent = (amt / total) * 100 if total > 0 else 0
            output.append(f"- {cat:<20}: ${amt:<11.2f} ({percent:<9.1f}%)")
        output.append("-" * 50)
        output.append(f"{'Total':<20}: ${total:<11.2f} {'100.0':<9}")
        output.append("=" * 50)

        return "\n".join(output)
    
    def generate_alert_report(self, alerts: List[Tuple[Expense, str]]) -> str:
        """SR-10, PY-OUT-03: Generate alert report"""
        output = []
        output.append("=" * 50)
        output.append("Alert Report")
        output.append("=" * 50)
        if not alerts:
            output.append("No alerts triggered.")
        else:
            for expense, msg in alerts:
                if expense:
                    output.append(f"- {msg} (Expense: {expense.category} on {expense.date} for ${expense.amount:.2f})")
                else:
                    output.append(f"- {msg}")
        output.append("=" * 50)
        return "\n".join(output)