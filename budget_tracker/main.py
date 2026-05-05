from .storage import ExpenseStorage
from .validation import InputValidator
from .alerts import AlertEngine
from .reports import ReportGenerator

class BudgetTrackerApp:
    """Main application class to manage expenses, alerts, and reports"""

    def __init__(self):
        self.storage = ExpenseStorage()
        self.validator = InputValidator()

    def run(self):
        """Main loop to run the application"""
        while True:
            self._show_main_menu()
            choice = input("\nSelect an option: ").strip()

            if choice == "1":
                self._manual_entry_flow()
            elif choice == "2":
                self._csv_import_flow()
            elif choice == "3":
                self._set_budget_flow()
            elif choice == "4":
                self._reports_menu()
            elif choice == "5":
                print("\nExiting application.")
                break
            else:
                print("\nInvalid option. Please try again.")
            
    def _show_main_menu(self):
        print("\n" + "=" * 50)
        print("Student Budget Tracker")
        print("=" * 50)
        print(f"Current budget target: ${self.storage.budget_target:.2f}") if self.storage.budget_target > 0 else "No budget target set"
        print("-" * 50)
        print("1. Manual Expense Entry")
        print("2. Import Expenses from CSV")
        print("3. Set Budget Target")
        print("4. Generate Reports")
        print("5. Exit")

    def _manual_entry_flow(self):
        """SR-01, SR-02: Manual expense entry with validation"""
        print("\n" + "-" * 50)
        print("Manual Expense Entry")
        print("-" * 50)
        while True:
            date = input("Enter date (YYYY-MM-DD): ").strip()
            valid, result, msg = self.validator.validate_date(date)
            if valid:
                date = result
                break
            print(f"Error: {msg}")
        while True:
            amount_str = input("Enter amount: ").strip()
            valid, amount, msg = self.validator.validate_amount(amount_str)
            if valid:
                break
            print(f"Error: {msg}")
        while True:
            category = input("Enter category: ").strip()
            valid, category, msg = self.validator.validate_category(category)
            if valid:
                break
            print(f"Error: {msg}")
        note = input("Enter note (optional): ").strip()

        if self.storage.add_expense_manual(date, amount, category, note):
            print("Expense added successfully.")
        else:
            print("Failed to add expense.")
        
    def _csv_import_flow(self):
        """SR-03, SR-04: CSV import flow with validation and error handling"""
        print("\n" + "-" * 50)
        print("Import Expenses from CSV")
        print("-" * 50)
        filepath = input("Enter path to CSV file: ").strip()
        successful, skipped, errors = self.storage.import_expenses_from_csv(filepath)
        print(f"\nImport completed. {successful} expenses added, {skipped} rows skipped.")
        if errors:
            print("Errors encountered during import:")
            for err in errors:
                print(f"- {err}")
            if len(errors) > 0:
                print("Invalid file has been moved to quarantine.")

    def _set_budget_flow(self):
        """SR-06: Set monthly budget target with validation"""
        print("\n" + "-" * 50)
        print("Set Monthly Budget Target")
        print("-" * 50)
        while True:
            target_str = input("Enter monthly budget target ($): ").strip()
            valid, target, msg = self.validator.validate_budget_target(target_str)
            if valid:
                if self.storage.set_budget_target(target):
                    print("Budget target set successfully.")
                else:
                    print("Failed to set budget target.")
                break
            print(f"Error: {msg}")
    
    def _reports_menu(self):
        """SR-07: User-selectable outputs"""
        if not self.storage.expenses:
            print("\nNo expenses recorded. Add expenses before generating reports.")
            return
        while True:
            print("\n" + "-" * 50)
            print("Generate Reports")
            print("-" * 50)
            print("1. Weekly Spending Summary")
            print("2. Category Breakdown")
            print("3. Alert Report")
            print("4. Back to Main Menu")
            choice = input("\nSelect a report to generate: ").strip()
            if choice == "1":
                self._show_weekly_summary()
            elif choice == "2":
                self._show_category_breakdown()
            elif choice == "3":
                self._show_alert_report()
            elif choice == "4":
                break
            else:
                print("\nInvalid option.")
    def _show_weekly_summary(self):
        """Generate weekly spending summary report"""
        report_gen = ReportGenerator(self.storage.expenses, self.storage.budget_target)
        print(report_gen.generate_weekly_summary())
    
    def _show_category_breakdown(self):
        """Generate category breakdown report"""
        report_gen = ReportGenerator(self.storage.expenses, self.storage.budget_target)
        print(report_gen.generate_category_breakdown())

    def _show_alert_report(self):
        """Generate alert report"""
        alert_engine = AlertEngine(self.storage.expenses, self.storage.budget_target)
        alerts = alert_engine.get_all_alerts()
        report_gen = ReportGenerator(self.storage.expenses, self.storage.budget_target)
        print(report_gen.generate_alert_report(alerts))