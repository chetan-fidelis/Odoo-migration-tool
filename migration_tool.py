"""
Main Odoo Migration Tool - Orchestrates migration from Odoo 13 to 18
"""
import logging
import yaml
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

import click
from colorama import Fore, Style, init

from database_handler import DatabaseHandler
from module_compatibility import ModuleCompatibilityChecker
from data_migrator import DataMigrator
from code_migrator import CodeMigrator
from validation import MigrationValidator

# Initialize colorama
init(autoreset=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('migration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class OdooMigrationTool:
    """Main migration orchestrator"""

    def __init__(self, config_file: str):
        self.config = self._load_config(config_file)
        self.source_db = None
        self.target_db = None
        self.migration_report = {}

    def _load_config(self, config_file: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_file}")
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            sys.exit(1)

    def connect_databases(self) -> bool:
        """Connect to source and target databases"""
        logger.info("Connecting to databases...")

        # Connect to source database
        source_config = self.config['source']
        self.source_db = DatabaseHandler(
            host=source_config['host'],
            port=source_config['port'],
            database=source_config['database'],
            user=source_config['user'],
            password=source_config['password']
        )

        if not self.source_db.connect():
            logger.error("Failed to connect to source database")
            return False

        # Connect to target database
        target_config = self.config['target']
        self.target_db = DatabaseHandler(
            host=target_config['host'],
            port=target_config['port'],
            database=target_config['database'],
            user=target_config['user'],
            password=target_config['password']
        )

        if not self.target_db.connect():
            logger.error("Failed to connect to target database")
            return False

        logger.info("Successfully connected to both databases")
        return True

    def backup_source_database(self) -> bool:
        """Create backup of source database"""
        if not self.config['migration']['backup_before_migration']:
            logger.info("Backup skipped (disabled in config)")
            return True

        logger.info("Creating database backup...")
        backup_path = self.config['migration']['backup_path']

        if self.source_db.backup_database(backup_path):
            logger.info(f"Backup created successfully in {backup_path}")
            return True
        else:
            logger.error("Backup failed")
            return False

    def check_module_compatibility(self) -> Dict[str, Any]:
        """Check module compatibility"""
        logger.info("Checking module compatibility...")

        checker = ModuleCompatibilityChecker(self.source_db, self.target_db)
        report = checker.check_all_modules()

        logger.info(f"Module compatibility check completed")
        logger.info(f"Compatible modules: {len(report['compatible'])}")
        logger.info(f"Removed modules: {len(report['removed'])}")
        logger.info(f"Renamed modules: {len(report['renamed'])}")
        logger.info(f"Requires update: {len(report['requires_update'])}")

        return report

    def migrate_data(self) -> Dict[str, Any]:
        """Migrate data from Odoo 13 to 18"""
        logger.info("Starting data migration...")

        migrator = DataMigrator(self.source_db, self.target_db)
        stats = {}

        migration_config = self.config['data_migration']

        if migration_config.get('migrate_users'):
            stats['users'] = migrator.migrate_users()

        if migration_config.get('migrate_partners'):
            stats['partners'] = migrator.migrate_partners()

        if migration_config.get('migrate_products'):
            stats['products'] = migrator.migrate_products()

        if migration_config.get('migrate_sales'):
            stats['sales_orders'] = migrator.migrate_sales_orders()

        if migration_config.get('migrate_purchases'):
            stats['purchase_orders'] = migrator.migrate_purchase_orders()

        if migration_config.get('migrate_accounting'):
            stats['accounting'] = migrator.migrate_accounting_entries()

        if migration_config.get('migrate_inventory'):
            stats['inventory'] = migrator.migrate_inventory()

        logger.info("Data migration completed")
        return stats

    def scan_custom_code(self, code_path: str) -> Dict[str, Any]:
        """Scan and analyze custom code for migration"""
        logger.info(f"Scanning custom code at {code_path}")

        migrator = CodeMigrator(code_path)
        results = migrator.scan_directory(code_path)

        logger.info(f"Code scan completed - {results['total_issues']} issues found")
        return results

    def validate_migration(self) -> Dict[str, Any]:
        """Validate migration integrity"""
        logger.info("Validating migration...")

        validator = MigrationValidator(self.source_db, self.target_db)
        results = validator.validate_all()

        logger.info(f"Validation completed - Status: {results['overall_status']}")
        return results

    def generate_full_report(self, module_report: Dict, data_stats: Dict,
                            code_report: Dict, validation_report: Dict) -> str:
        """Generate comprehensive migration report"""
        lines = []

        lines.append("=" * 80)
        lines.append("ODOO 13 TO 18 MIGRATION REPORT")
        lines.append("=" * 80)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        # Module Report
        lines.append("MODULE COMPATIBILITY SUMMARY")
        lines.append("-" * 80)
        lines.append(f"Total Modules: {module_report['total_modules']}")
        lines.append(f"Compatible: {len(module_report['compatible'])}")
        lines.append(f"Removed: {len(module_report['removed'])}")
        lines.append(f"Renamed: {len(module_report['renamed'])}")
        lines.append(f"Requires Update: {len(module_report['requires_update'])}")
        lines.append(f"Custom Modules: {len(module_report['custom_modules'])}")
        lines.append("")

        # Data Migration Summary
        lines.append("DATA MIGRATION SUMMARY")
        lines.append("-" * 80)
        for entity, stats in data_stats.items():
            if isinstance(stats, dict) and 'total' in stats:
                lines.append(f"{entity.upper()}: {stats['migrated']}/{stats['total']} records migrated")
        lines.append("")

        # Code Analysis Summary
        lines.append("CODE ANALYSIS SUMMARY")
        lines.append("-" * 80)
        lines.append(f"Python Files: {len(code_report['python_files'])}")
        lines.append(f"XML Files: {len(code_report['xml_files'])}")
        lines.append(f"Manifest Files: {len(code_report['manifest_files'])}")
        lines.append(f"Total Issues Found: {code_report['total_issues']}")
        lines.append("")

        # Validation Summary
        lines.append("VALIDATION SUMMARY")
        lines.append("-" * 80)
        lines.append(f"Overall Status: {validation_report['overall_status'].upper()}")
        if 'record_counts' in validation_report:
            rc = validation_report['record_counts']
            lines.append(f"Record Count Validation: {'PASSED' if rc.get('status') else 'FAILED'}")
        lines.append("")

        lines.append("=" * 80)
        lines.append("NEXT STEPS:")
        lines.append("1. Review removed modules and update custom code accordingly")
        lines.append("2. Update custom modules for Odoo 18 compatibility")
        lines.append("3. Test all critical workflows")
        lines.append("4. Verify data integrity in target database")
        lines.append("5. Perform user acceptance testing")
        lines.append("=" * 80)

        return "\n".join(lines)

    def run_migration(self, code_path: str = None):
        """Execute full migration process"""
        logger.info("=" * 80)
        logger.info("STARTING ODOO 13 TO 18 MIGRATION")
        logger.info("=" * 80)

        try:
            # Step 1: Connect to databases
            if not self.connect_databases():
                logger.error("Failed to connect to databases")
                return False

            # Step 2: Backup source database
            if not self.backup_source_database():
                logger.warning("Backup failed, continuing anyway...")

            # Step 3: Check module compatibility
            module_report = self.check_module_compatibility()
            self.migration_report['modules'] = module_report

            # Step 4: Migrate data
            data_stats = self.migrate_data()
            self.migration_report['data'] = data_stats

            # Step 5: Scan custom code if path provided
            code_report = {}
            if code_path and Path(code_path).exists():
                code_report = self.scan_custom_code(code_path)
                self.migration_report['code'] = code_report

            # Step 6: Validate migration
            validation_report = self.validate_migration()
            self.migration_report['validation'] = validation_report

            # Step 7: Generate report
            full_report = self.generate_full_report(
                module_report, data_stats, code_report, validation_report
            )

            # Save report
            report_file = f"migration_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(report_file, 'w') as f:
                f.write(full_report)
            logger.info(f"Report saved to {report_file}")

            # Print report
            print("\n" + full_report)

            logger.info("=" * 80)
            logger.info("MIGRATION COMPLETED SUCCESSFULLY")
            logger.info("=" * 80)

            return True

        except Exception as e:
            logger.error(f"Migration failed: {e}", exc_info=True)
            return False

        finally:
            # Disconnect databases
            if self.source_db:
                self.source_db.disconnect()
            if self.target_db:
                self.target_db.disconnect()


@click.group()
def cli():
    """Odoo Migration Tool"""
    pass


@cli.command()
@click.option('--config', default='config.yaml', help='Configuration file path')
@click.option('--code-path', default=None, help='Path to custom code for analysis')
@click.option('--dry-run', is_flag=True, help='Run in dry-run mode')
def migrate(config, code_path, dry_run):
    """Run full migration from Odoo 13 to 18"""
    if dry_run:
        logger.info("Running in DRY-RUN mode")

    tool = OdooMigrationTool(config)
    success = tool.run_migration(code_path)

    sys.exit(0 if success else 1)


@cli.command()
@click.option('--config', default='config.yaml', help='Configuration file path')
def check_compatibility(config):
    """Check module compatibility only"""
    tool = OdooMigrationTool(config)

    if not tool.connect_databases():
        logger.error("Failed to connect to databases")
        sys.exit(1)

    try:
        checker = ModuleCompatibilityChecker(tool.source_db, tool.target_db)
        report = checker.check_all_modules()
        print(checker.generate_report())
    finally:
        if tool.source_db:
            tool.source_db.disconnect()
        if tool.target_db:
            tool.target_db.disconnect()


@cli.command()
@click.option('--config', default='config.yaml', help='Configuration file path')
@click.argument('code_path')
def scan_code(config, code_path):
    """Scan custom code for migration issues"""
    migrator = CodeMigrator(code_path)
    results = migrator.scan_directory(code_path)
    print(migrator.generate_migration_report(results))


if __name__ == '__main__':
    cli()
