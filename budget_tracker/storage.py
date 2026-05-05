import csv
import json
import os
import shutil
from datetime import datetime
from typing import List, Optional, Tuple
from .models import Expense

class ExpenseStorage:
    """SR-05, NFR-01: Local data persistence with backup and recovery"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.expenses_file = os.path.join(self.data_dir, "expenses.csv")
        self.backup_file = os.path.join(self.data_dir, "expenses_data.backup")
        self.config_file = os.path.join(self.data_dir, "config.json")
        self.invalid_dir = os.path.join(self.data_dir, "invalid_imports")
        self.expenses: List[Expense] = []
        self.budget_target: float = 0.0
        self.last_error: str = ""

        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(self.invalid_dir, exist_ok=True)

        self.load_expenses()
        self.load_config()

    def _create_backup(self) -> bool:
        """Create a backup of the current expenses file - dependability feature"""
        try:
            if os.path.exists(self.expenses_file):
                shutil.copy2(self.expenses_file, self.backup_file)
            return True
        except Exception as e:
            self.last_error = f"Failed to create backup: {str(e)}"
            return False
    
    def _recover_from_backup(self) -> bool:
        """Recover expenses from backup file - dependability feature"""
        try:
            if os.path.exists(self.backup_file):
                shutil.copy2(self.backup_file, self.expenses_file)
                return True
            else:
                self.last_error = "No backup file found for recovery."
                print(self.last_error)
                return False
        except Exception as e:
            self.last_error = f"Failed to recover from backup: {str(e)}"
            return False
        
    def load_expenses(self) -> bool:
        """Load expenses from CSV file with error handling"""
        if not os.path.exists(self.expenses_file):
            self.expenses = []
            return True  # No file to load, start with empty list
        try:
            self.expenses = []
            with open(self.expenses_file, 'r') as f:
                reader = csv.reader(f)
                header = next(reader, None)  # Skip header
                for row in reader:
                    expense = Expense.from_csv_row(row)
                    if expense:
                        self.expenses.append(expense)
                    else:
                        print(f"Skipping invalid row: {row}")
            return True
        except Exception as e:
            self.last_error = f"Failed to load expenses: {str(e)}"
            if self._recover_from_backup():
                return self.load_expenses()  # Retry loading after recovery
            print(self.last_error)
            return False
        
    def save_expenses(self) -> bool:
        """Save expenses to CSV file with backup and error handling"""
        self._create_backup()  # Create backup before saving
        if not self._create_backup():
            print(self.last_error)
            return False
        try:
            with open(self.expenses_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["date", "amount", "category", "note"])  # Header
                for expense in self.expenses:
                    writer.writerow([expense.date, expense.amount, expense.category, expense.note])
            return True
        except Exception as e:
            self.last_error = f"Failed to save expenses: {str(e)}"
            print(self.last_error)
            return False
        
    def add_expense_manual(self, date: str, amount: float, category: str, note: str = "") -> bool:
        """SR-01, PY-IN-01: Manual expense entry"""
        try:
            expense = Expense(date=date, amount=amount, category=category, note=note)
            self.expenses.append(expense)
            return self.save_expenses()
        except Exception as e:
            self.last_error = f"Failed to add expense: {str(e)}"
            print(self.last_error)
            return False
        
    def import_expenses_from_csv(self, filepath: str) -> Tuple[int, int, List[str]]:
        """SR-03, SR-04, PY-IN-02, PY-ERR-01: CSV import with validation"""
        if not os.path.exists(filepath):
            return 0, 0, ["File does not exist"]
        if not filepath.lower().endswith('.csv'):
            self._quarantine_file(filepath)
            return 0, 0, ["Invalid file format. Only CSV files are accepted."]
        successful = 0
        skipped = 0
        errors = []
        try:
            with open(filepath, 'r') as f:
                reader = csv.reader(f)
                header = next(reader, None)  # Skip header
                for i, row in enumerate(reader, start=2):  # Start at 2 to account for header
                    expense = Expense.from_csv_row(row)
                    if expense:
                        self.expenses.append(expense)
                        successful += 1
                    else:
                        print(f"Skipping invalid row during import: {row}")
                        skipped += 1
                        errors.append(f"Row {i}: Invalid data format")
            if successful > 0:
                self.save_expenses()
            return successful, skipped, errors
        except Exception as e:
            self.last_error = f"Failed to import expenses: {str(e)}"
            print(self.last_error)
            return 0, 0, [str(e)]
    
    def _quarantine_file(self, filepath: str) -> None:
        """Security: Move invalid files to quarantine directory"""
        import shutil
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        basename = os.path.basename(filepath)
        quarantine_path = os.path.join(self.invalid_dir, f"{timestamp}_{basename}")
        shutil.move(filepath, quarantine_path)
        self.last_error = f"Invalid file moved to quarantine: {quarantine_path}"
    
    def set_budget_target(self, target: float) -> bool:
        """SR-06: Set monthly budget target"""
        if target <= 0:
            self.last_error = "Budget target must be greater than zero."
            print(self.last_error)
            return False
        self.budget_target = target
        return self.save_config()
    
    def save_config(self) -> bool:
        """Save configuration to JSON file"""
        try:
            config = {"budget_target": self.budget_target}
            with open(self.config_file, 'w') as f:
                json.dump(config, f)
            return True
        except Exception as e:
            self.last_error = f"Failed to save config: {str(e)}"
            print(self.last_error)
            return False
        
    def load_config(self) -> bool:
        """Load configuration from JSON file"""
        if not os.path.exists(self.config_file):
            self.budget_target = 0.0
            return True  # No config file, use defaults
        try:
            with open(self.config_file, 'r') as f:
                config = json.load(f)
                self.budget_target = config.get("budget_target", 0.0)
            return True
        except Exception as e:
            self.last_error = f"Failed to load config: {str(e)}"
            print(self.last_error)
            return False
    
    def get_last_error(self) -> str:
        return self.last_error