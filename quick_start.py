#!/usr/bin/env python3
"""
Quick start script for Odoo migration
"""
import os
import sys
import logging
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from migration_tool import OdooMigrationTool
from utils import MigrationUtils, MigrationUtils as Utils
import yaml

logger = logging.getLogger(__name__)


def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('migration.log'),
            logging.StreamHandler()
        ]
    )


def create_sample_config():
    """Create sample configuration file"""
    config = {
        'source': {
            'host': 'localhost',
            'port': 5432,
            'database': 'odoo13_db',
            'user': 'odoo',
            'password': 'odoo_password'
        },
        'target': {
            'host': 'localhost',
            'port': 5432,
            'database': 'odoo18_db',
            'user': 'odoo',
            'password': 'odoo_password'
        },
        'migration': {
            'backup_before_migration': True,
            'backup_path': './backups',
            'log_path': './logs',
            'dry_run': False,
            'parallel_workers': 4,
            'chunk_size': 1000
        },
        'data_migration': {
            'migrate_users': True,
            'migrate_partners': True,
            'migrate_products': True,
            'migrate_sales': True,
            'migrate_purchases': True,
            'migrate_accounting': True,
            'migrate_inventory': True,
            'migrate_custom_data': True
        },
        'code_migration': {
            'convert_python_code': True,
            'update_xml_manifests': True,
            'migrate_views': True,
            'migrate_workflows': True,
            'migrate_security_rules': True
        },
        'validation': {
            'run_pre_migration_checks': True,
            'run_post_migration_checks': True,
            'validate_data_integrity': True,
            'compare_record_counts': True
        }
    }

    with open('config.yaml', 'w') as f:
        yaml.dump(config, f, default_flow_style=False)

    print("Sample config.yaml created. Please update it with your database details.")


def interactive_setup():
    """Interactive setup wizard"""
    Utils.print_header("ODOO MIGRATION TOOL - SETUP WIZARD")

    print("This wizard will help you set up the migration tool.\n")

    # Ask for source database details
    print("SOURCE DATABASE (Odoo 13):")
    source_host = input("  Host [localhost]: ").strip() or "localhost"
    source_port = input("  Port [5432]: ").strip() or "5432"
    source_db = input("  Database name: ").strip()
    source_user = input("  Username [odoo]: ").strip() or "odoo"
    source_pass = input("  Password: ").strip()

    # Ask for target database details
    print("\nTARGET DATABASE (Odoo 18):")
    target_host = input("  Host [localhost]: ").strip() or "localhost"
    target_port = input("  Port [5432]: ").strip() or "5432"
    target_db = input("  Database name: ").strip()
    target_user = input("  Username [odoo]: ").strip() or "odoo"
    target_pass = input("  Password: ").strip()

    # Ask for custom code path
    print("\nCUSTOM CODE:")
    code_path = input("  Path to custom modules [none]: ").strip() or None

    # Create configuration
    config = {
        'source': {
            'host': source_host,
            'port': int(source_port),
            'database': source_db,
            'user': source_user,
            'password': source_pass
        },
        'target': {
            'host': target_host,
            'port': int(target_port),
            'database': target_db,
            'user': target_user,
            'password': target_pass
        },
        'migration': {
            'backup_before_migration': True,
            'backup_path': './backups',
            'log_path': './logs',
            'dry_run': False,
            'parallel_workers': 4,
            'chunk_size': 1000
        },
        'data_migration': {
            'migrate_users': True,
            'migrate_partners': True,
            'migrate_products': True,
            'migrate_sales': True,
            'migrate_purchases': True,
            'migrate_accounting': True,
            'migrate_inventory': True,
            'migrate_custom_data': True
        },
        'code_migration': {
            'convert_python_code': True,
            'update_xml_manifests': True,
            'migrate_views': True,
            'migrate_workflows': True,
            'migrate_security_rules': True
        },
        'validation': {
            'run_pre_migration_checks': True,
            'run_post_migration_checks': True,
            'validate_data_integrity': True,
            'compare_record_counts': True
        }
    }

    # Save configuration
    with open('config.yaml', 'w') as f:
        yaml.dump(config, f, default_flow_style=False)

    Utils.print_success("Configuration saved to config.yaml")

    return config, code_path


def main():
    """Main entry point"""
    setup_logging()

    Utils.print_header("ODOO 13 TO 18 MIGRATION TOOL")

    print("Options:")
    print("  1. Interactive Setup")
    print("  2. Use existing config.yaml")
    print("  3. Create sample config.yaml")
    print("  4. Check module compatibility")
    print("  5. Scan custom code")
    print("  6. Run full migration")
    print("  7. Exit")
    print()

    choice = input("Select option (1-7): ").strip()

    if choice == '1':
        # Interactive setup
        config, code_path = interactive_setup()

        print("\nConfiguration created. You can now run the migration.")
        print("Run: python migration_tool.py migrate --config config.yaml")

    elif choice == '2':
        # Use existing config
        if not Path('config.yaml').exists():
            Utils.print_error("config.yaml not found!")
            return

        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)

        # Validate config
        errors = MigrationUtils.validate_config(config)
        if errors:
            Utils.print_error("Configuration errors:")
            for error in errors:
                print(f"  - {error}")
            return

        Utils.print_success("Configuration loaded successfully")

        # Ask what to do
        print("\nWhat would you like to do?")
        print("  1. Check module compatibility")
        print("  2. Scan custom code")
        print("  3. Run full migration")
        print()

        action = input("Select action (1-3): ").strip()

        if action == '1':
            tool = OdooMigrationTool('config.yaml')
            if tool.connect_databases():
                from module_compatibility import ModuleCompatibilityChecker
                checker = ModuleCompatibilityChecker(tool.source_db, tool.target_db)
                report = checker.check_all_modules()
                print("\n" + checker.generate_report())
                tool.source_db.disconnect()
                tool.target_db.disconnect()

        elif action == '2':
            code_path = input("Enter path to custom modules: ").strip()
            if Path(code_path).exists():
                from code_migrator import CodeMigrator
                migrator = CodeMigrator(code_path)
                results = migrator.scan_directory(code_path)
                print("\n" + migrator.generate_migration_report(results))
            else:
                Utils.print_error(f"Path not found: {code_path}")

        elif action == '3':
            code_path = input("Enter path to custom modules (or press Enter to skip): ").strip() or None
            tool = OdooMigrationTool('config.yaml')
            success = tool.run_migration(code_path)
            sys.exit(0 if success else 1)

    elif choice == '3':
        # Create sample config
        create_sample_config()

    elif choice == '4':
        # Check compatibility
        if not Path('config.yaml').exists():
            Utils.print_error("config.yaml not found! Run option 1 or 3 first.")
            return

        tool = OdooMigrationTool('config.yaml')
        if tool.connect_databases():
            from module_compatibility import ModuleCompatibilityChecker
            checker = ModuleCompatibilityChecker(tool.source_db, tool.target_db)
            report = checker.check_all_modules()
            print("\n" + checker.generate_report())
            tool.source_db.disconnect()
            tool.target_db.disconnect()

    elif choice == '5':
        # Scan code
        code_path = input("Enter path to custom modules: ").strip()
        if Path(code_path).exists():
            from code_migrator import CodeMigrator
            migrator = CodeMigrator(code_path)
            results = migrator.scan_directory(code_path)
            print("\n" + migrator.generate_migration_report(results))
        else:
            Utils.print_error(f"Path not found: {code_path}")

    elif choice == '6':
        # Full migration
        if not Path('config.yaml').exists():
            Utils.print_error("config.yaml not found! Run option 1 or 3 first.")
            return

        code_path = input("Enter path to custom modules (or press Enter to skip): ").strip() or None
        tool = OdooMigrationTool('config.yaml')
        success = tool.run_migration(code_path)
        sys.exit(0 if success else 1)

    elif choice == '7':
        print("Exiting...")
        sys.exit(0)

    else:
        Utils.print_error("Invalid option!")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nMigration cancelled by user.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        Utils.print_error(f"An error occurred: {e}")
        sys.exit(1)
