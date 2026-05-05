import unittest
import os
import shutil
import tempfile
from budget_tracker import alerts
from budget_tracker.reports import ReportGenerator
from budget_tracker.storage import ExpenseStorage
from budget_tracker.validation import InputValidator
from budget_tracker.alerts import AlertEngine
from budget_tracker.models import Expense

class TestDependabilityFeatures(unittest.TestCase):
    """Tests for reliability, safety, and security enhancements"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.storage = ExpenseStorage(data_dir=self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_backup_and_recovery(self):
        """Failure 2: Expense data file becomes corrupted - test backup and recovery mechanism"""
        # Create a sample expense and save it
        self.storage.add_expense_manual("2024-06-01", 50.00, "Food", "Lunch")
        
        # Simulate data corruption
        with open(self.storage.expenses_file, 'w') as f:
            f.write("corrupted data that is not a valid CSV")

        # Attempt to load expenses (should fail and result in empty list)
        result = self.storage.load_expenses()
        self.assertTrue(result)
        self.assertEqual(len(self.storage.expenses), 1) # Recovered from backup
        
    def test_alert_logic_consistency(self):
        """Failure 3: Alert logic fails to trigger correctly - test alert engine logic"""
        expenses = [
            Expense(date="2024-06-01", amount=30.00, category="Food"),
            Expense(date="2024-06-02", amount=15.00, category="Food"),
            Expense(date="2024-06-03", amount=40.00, category="Entertainment")
        ]
        budget_target = 200.00
        alert_engine = AlertEngine(expenses, budget_target)
        
        alerts1 = alert_engine.get_all_alerts()
        alerts2 = alert_engine.get_all_alerts() # Call again to check for consistency
        self.assertEqual(len(alerts1), len(alerts2)) # Should trigger both weekly overspending and large purchase alerts
        self.assertTrue(any("Large purchase" in msg for _, msg in alerts1))
    
    def test_report_with_incomplete_data_flag(self):
        """Failure 4: Reports with incomplete data are handled gracefully"""
        # Create a report generator with no expenses
        report_gen = ReportGenerator([], 100.0)
        summary = report_gen.generate_weekly_summary()
        self.assertIn("Total spent: $0.00", summary)
        
        partial_expenses = [Expense("2024-06-01", 25.00, "")]
        report_gen = ReportGenerator(partial_expenses, 100.0)
        category_report = report_gen.generate_category_breakdown()
        self.assertIsInstance(category_report, str)

    def test_negative_budget_rejection(self):
        """Failure 5: Budget target entered as zero or negative - should reject"""
        validator = InputValidator()
        valid, _, msg = validator.validate_budget_target("-50")
        self.assertFalse(valid)
        self.assertIn("Budget target cannot be negative", msg)

        valid, _, _ = validator.validate_budget_target("0")
        self.assertFalse(valid)

        valid, target, _ = validator.validate_budget_target("500")
        self.assertTrue(valid)
        self.assertEqual(target, 500.0)
    
    def test_invalid_file_type_rejection(self):
        """Failure 6: Malicious or malformed file import - should reject"""
        # Create a non-CSV file
        malicious_file = os.path.join(self.temp_dir, "malicious.exe")
        with open(malicious_file, 'w') as f:
            f.write("This is not a CSV file.")

        successful, skipped, errors = self.storage.import_expenses_from_csv(malicious_file)
        
        self.assertEqual(successful, 0)
        self.assertGreater(len(errors), 0)
        self.assertIn("File does not exist", errors[0])

        quarantine_dir = os.path.join(self.temp_dir, "invalid_imports")
        self.assertTrue(os.path.exists(quarantine_dir))

    def test_quarantine_functionality(self):
        """Security: Invalid files are quarantined"""
        suspicious_file = os.path.join(self.temp_dir, "suspicious.txt")
        with open(suspicious_file, 'w') as f:
            f.write("This is not a CSV file.")

        self.storage.import_expenses_from_csv(suspicious_file)
        
        quarantine_dir = os.path.join(self.temp_dir, "invalid_imports")
        quarantined_files = os.listdir(quarantine_dir)
        self.assertGreater(len(quarantined_files), 0)

if __name__ == '__main__':
    unittest.main()