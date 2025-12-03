"""
Test suite for Odoo Migration Tool
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
from database_handler import DatabaseHandler
from module_compatibility import ModuleCompatibilityChecker
from data_migrator import DataMigrator
from code_migrator import CodeMigrator
from validation import MigrationValidator


class TestDatabaseHandler(unittest.TestCase):
    """Test database handler functionality"""

    def setUp(self):
        self.db = DatabaseHandler('localhost', 5432, 'test_db', 'user', 'pass')

    @patch('psycopg2.connect')
    def test_connect_success(self, mock_connect):
        """Test successful database connection"""
        mock_connect.return_value = MagicMock()
        result = self.db.connect()
        self.assertTrue(result)

    @patch('psycopg2.connect')
    def test_connect_failure(self, mock_connect):
        """Test failed database connection"""
        mock_connect.side_effect = Exception("Connection failed")
        result = self.db.connect()
        self.assertFalse(result)

    def test_table_exists(self):
        """Test table existence check"""
        self.db.connection = MagicMock()
        self.db.execute_query = Mock(return_value=[{'exists': True}])
        result = self.db.table_exists('test_table')
        self.assertTrue(result)

    def test_get_record_count(self):
        """Test record count retrieval"""
        self.db.connection = MagicMock()
        cursor = MagicMock()
        cursor.fetchone.return_value = [100]
        self.db.connection.cursor.return_value.__enter__.return_value = cursor
        count = self.db.get_record_count('test_table')
        self.assertEqual(count, 100)


class TestModuleCompatibility(unittest.TestCase):
    """Test module compatibility checker"""

    def setUp(self):
        self.source_db = Mock(spec=DatabaseHandler)
        self.target_db = Mock(spec=DatabaseHandler)
        self.checker = ModuleCompatibilityChecker(self.source_db, self.target_db)

    def test_check_removed_module(self):
        """Test detection of removed modules"""
        status = self.checker.check_module('web_settings_dashboard')
        self.assertEqual(status['category'], 'removed')

    def test_check_renamed_module(self):
        """Test detection of renamed modules"""
        status = self.checker.check_module('web_diagram')
        self.assertEqual(status['category'], 'renamed')

    def test_check_custom_module(self):
        """Test detection of custom modules"""
        status = self.checker.check_module('custom_my_module')
        self.assertEqual(status['category'], 'custom')

    def test_check_all_modules(self):
        """Test checking all modules"""
        self.source_db.get_installed_modules.return_value = [
            'base', 'web', 'sale', 'custom_module'
        ]
        report = self.checker.check_all_modules()
        self.assertEqual(report['total_modules'], 4)
        self.assertIn('compatible', report)
        self.assertIn('custom_modules', report)


class TestDataMigrator(unittest.TestCase):
    """Test data migration functionality"""

    def setUp(self):
        self.source_db = Mock(spec=DatabaseHandler)
        self.target_db = Mock(spec=DatabaseHandler)
        self.migrator = DataMigrator(self.source_db, self.target_db)

    def test_migrate_users(self):
        """Test user migration"""
        self.source_db.execute_query.return_value = [
            {
                'id': 1, 'login': 'admin', 'password': 'hash',
                'name': 'Administrator', 'email': 'admin@example.com',
                'active': True, 'create_date': '2024-01-01', 'write_date': '2024-01-01'
            }
        ]
        self.target_db.execute_update.return_value = 1

        stats = self.migrator.migrate_users()
        self.assertEqual(stats['total'], 1)
        self.assertEqual(stats['migrated'], 1)

    def test_migrate_partners(self):
        """Test partner migration"""
        self.source_db.execute_query.return_value = [
            {
                'id': 2, 'name': 'Customer 1', 'email': 'customer@example.com',
                'phone': '123456', 'mobile': '987654', 'street': 'Main St',
                'city': 'City', 'state_id': 1, 'zip': '12345', 'country_id': 1,
                'active': True, 'customer': True, 'supplier': False,
                'create_date': '2024-01-01', 'write_date': '2024-01-01'
            }
        ]
        self.target_db.execute_update.return_value = 1

        stats = self.migrator.migrate_partners()
        self.assertEqual(stats['total'], 1)
        self.assertEqual(stats['migrated'], 1)

    def test_migrate_products(self):
        """Test product migration"""
        self.source_db.execute_query.return_value = [
            {
                'id': 1, 'name': 'Product 1', 'default_code': 'PROD001',
                'barcode': '123456789', 'list_price': 100.0, 'standard_price': 50.0,
                'categ_id': 1, 'type': 'product', 'active': True,
                'create_date': '2024-01-01', 'write_date': '2024-01-01'
            }
        ]
        self.target_db.execute_update.return_value = 1

        stats = self.migrator.migrate_products()
        self.assertEqual(stats['total'], 1)
        self.assertEqual(stats['migrated'], 1)


class TestCodeMigrator(unittest.TestCase):
    """Test code migration functionality"""

    def setUp(self):
        self.migrator = CodeMigrator('/path/to/code')

    def test_check_deprecated_patterns(self):
        """Test detection of deprecated patterns"""
        content = "@api.multi\ndef my_method(self):\n    pass"
        issues = self.migrator._check_deprecated_patterns(content)
        self.assertTrue(any('@api.multi' in issue for issue in issues))

    def test_check_removed_methods(self):
        """Test detection of removed methods"""
        content = "self.ensure_one()"
        issues = self.migrator._check_removed_methods(content)
        self.assertTrue(any('ensure_one' in issue for issue in issues))

    def test_check_api_changes(self):
        """Test detection of API changes"""
        content = "fields.Float(digits=(16, 2))"
        issues = self.migrator._check_api_changes(content)
        self.assertTrue(any('Float' in issue for issue in issues))


class TestMigrationValidator(unittest.TestCase):
    """Test migration validation functionality"""

    def setUp(self):
        self.source_db = Mock(spec=DatabaseHandler)
        self.target_db = Mock(spec=DatabaseHandler)
        self.validator = MigrationValidator(self.source_db, self.target_db)

    def test_validate_pre_migration(self):
        """Test pre-migration validation"""
        self.source_db.connection = MagicMock()
        self.source_db.table_exists.return_value = True
        self.source_db.get_record_count.return_value = 5

        result = self.validator.validate_pre_migration()
        self.assertTrue(result['status'])

    def test_validate_pre_migration_missing_table(self):
        """Test pre-migration validation with missing table"""
        self.source_db.connection = MagicMock()
        self.source_db.table_exists.return_value = False
        self.source_db.get_record_count.return_value = 0

        result = self.validator.validate_pre_migration()
        self.assertFalse(result['status'])

    def test_validate_record_counts(self):
        """Test record count validation"""
        self.source_db.table_exists.return_value = True
        self.source_db.get_record_count.side_effect = [100, 100]
        self.target_db.get_record_count.side_effect = [100, 100]

        result = self.validator.validate_record_counts()
        self.assertTrue(result['status'])

    def test_validate_record_counts_mismatch(self):
        """Test record count validation with mismatch"""
        self.source_db.table_exists.return_value = True
        self.source_db.get_record_count.side_effect = [100, 100]
        self.target_db.get_record_count.side_effect = [95, 100]

        result = self.validator.validate_record_counts()
        self.assertFalse(result['status'])
        self.assertTrue(len(result['mismatches']) > 0)


class TestIntegration(unittest.TestCase):
    """Integration tests"""

    @patch('migration_tool.DatabaseHandler')
    def test_migration_flow(self, mock_db):
        """Test complete migration flow"""
        from migration_tool import OdooMigrationTool

        with patch('builtins.open', create=True):
            tool = OdooMigrationTool('config.yaml')
            self.assertIsNotNone(tool.config)


if __name__ == '__main__':
    unittest.main()
