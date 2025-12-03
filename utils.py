"""
Utility functions for Odoo migration
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class MigrationUtils:
    """Utility functions for migration"""

    @staticmethod
    def create_backup_directory(backup_path: str) -> bool:
        """Create backup directory if it doesn't exist"""
        try:
            Path(backup_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"Backup directory created: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to create backup directory: {e}")
            return False

    @staticmethod
    def get_timestamp() -> str:
        """Get current timestamp"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    @staticmethod
    def save_json_report(data: Dict[str, Any], filename: str) -> bool:
        """Save report as JSON"""
        try:
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info(f"JSON report saved: {filename}")
            return True
        except Exception as e:
            logger.error(f"Failed to save JSON report: {e}")
            return False

    @staticmethod
    def load_json_report(filename: str) -> Optional[Dict]:
        """Load JSON report"""
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load JSON report: {e}")
            return None

    @staticmethod
    def format_table(headers: List[str], rows: List[List[str]]) -> str:
        """Format data as table"""
        from tabulate import tabulate
        return tabulate(rows, headers=headers, tablefmt='grid')

    @staticmethod
    def get_file_size(filepath: str) -> str:
        """Get human-readable file size"""
        try:
            size = os.path.getsize(filepath)
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.2f} {unit}"
                size /= 1024.0
            return f"{size:.2f} TB"
        except Exception as e:
            logger.error(f"Failed to get file size: {e}")
            return "Unknown"

    @staticmethod
    def get_directory_size(dirpath: str) -> str:
        """Get human-readable directory size"""
        try:
            total_size = 0
            for dirpath_item, dirnames, filenames in os.walk(dirpath):
                for filename in filenames:
                    filepath = os.path.join(dirpath_item, filename)
                    total_size += os.path.getsize(filepath)

            for unit in ['B', 'KB', 'MB', 'GB']:
                if total_size < 1024.0:
                    return f"{total_size:.2f} {unit}"
                total_size /= 1024.0
            return f"{total_size:.2f} TB"
        except Exception as e:
            logger.error(f"Failed to get directory size: {e}")
            return "Unknown"

    @staticmethod
    def validate_config(config: Dict[str, Any]) -> List[str]:
        """Validate configuration"""
        errors = []

        # Check source database config
        if 'source' not in config:
            errors.append("Missing 'source' database configuration")
        else:
            required_fields = ['host', 'port', 'database', 'user', 'password']
            for field in required_fields:
                if field not in config['source']:
                    errors.append(f"Missing 'source.{field}'")

        # Check target database config
        if 'target' not in config:
            errors.append("Missing 'target' database configuration")
        else:
            required_fields = ['host', 'port', 'database', 'user', 'password']
            for field in required_fields:
                if field not in config['target']:
                    errors.append(f"Missing 'target.{field}'")

        # Check migration config
        if 'migration' not in config:
            errors.append("Missing 'migration' configuration")

        return errors

    @staticmethod
    def print_header(text: str, width: int = 80):
        """Print formatted header"""
        print("\n" + "=" * width)
        print(text.center(width))
        print("=" * width + "\n")

    @staticmethod
    def print_section(text: str, width: int = 80):
        """Print formatted section"""
        print("\n" + text)
        print("-" * len(text) + "\n")

    @staticmethod
    def print_success(text: str):
        """Print success message"""
        from colorama import Fore, Style
        print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")

    @staticmethod
    def print_error(text: str):
        """Print error message"""
        from colorama import Fore, Style
        print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")

    @staticmethod
    def print_warning(text: str):
        """Print warning message"""
        from colorama import Fore, Style
        print(f"{Fore.YELLOW}⚠ {text}{Style.RESET_ALL}")

    @staticmethod
    def print_info(text: str):
        """Print info message"""
        from colorama import Fore, Style
        print(f"{Fore.CYAN}ℹ {text}{Style.RESET_ALL}")


class VersionMapper:
    """Map Odoo versions and features"""

    VERSION_FEATURES = {
        '13.0': {
            'python_version': '3.6+',
            'key_features': ['web_tour', 'web_settings_dashboard', 'board'],
            'removed_in': ['14.0', '15.0', '16.0', '17.0', '18.0']
        },
        '14.0': {
            'python_version': '3.6+',
            'key_changes': ['api.multi deprecated', 'api.one deprecated']
        },
        '15.0': {
            'python_version': '3.7+',
            'key_changes': ['web_diagram removed', 'web_tour merged']
        },
        '16.0': {
            'python_version': '3.8+',
            'key_changes': ['New web interface']
        },
        '17.0': {
            'python_version': '3.8+',
            'key_changes': ['Enhanced ORM']
        },
        '18.0': {
            'python_version': '3.9+',
            'key_features': ['Latest features', 'Performance improvements'],
            'breaking_changes': ['Float digits format', 'Model changes']
        }
    }

    @staticmethod
    def get_version_info(version: str) -> Dict[str, Any]:
        """Get version information"""
        return VersionMapper.VERSION_FEATURES.get(version, {})

    @staticmethod
    def get_migration_path(from_version: str, to_version: str) -> List[str]:
        """Get migration path between versions"""
        versions = ['13.0', '14.0', '15.0', '16.0', '17.0', '18.0']
        try:
            from_idx = versions.index(from_version)
            to_idx = versions.index(to_version)
            if from_idx < to_idx:
                return versions[from_idx:to_idx + 1]
        except ValueError:
            pass
        return []


class DataValidator:
    """Validate data for migration"""

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone format"""
        import re
        pattern = r'^[\d\s\-\+\(\)]{7,}$'
        return re.match(pattern, phone) is not None

    @staticmethod
    def validate_date(date_str: str) -> bool:
        """Validate date format"""
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False

    @staticmethod
    def validate_numeric(value: Any, min_val: float = None, max_val: float = None) -> bool:
        """Validate numeric value"""
        try:
            num = float(value)
            if min_val is not None and num < min_val:
                return False
            if max_val is not None and num > max_val:
                return False
            return True
        except (ValueError, TypeError):
            return False

    @staticmethod
    def validate_required_fields(record: Dict[str, Any], required_fields: List[str]) -> List[str]:
        """Validate required fields in record"""
        missing = []
        for field in required_fields:
            if field not in record or record[field] is None or record[field] == '':
                missing.append(field)
        return missing


class ReportGenerator:
    """Generate migration reports"""

    @staticmethod
    def generate_summary_report(migration_data: Dict[str, Any]) -> str:
        """Generate summary report"""
        lines = []

        lines.append("MIGRATION SUMMARY")
        lines.append("=" * 50)
        lines.append("")

        if 'modules' in migration_data:
            modules = migration_data['modules']
            lines.append(f"Total Modules: {modules.get('total_modules', 0)}")
            lines.append(f"Compatible: {len(modules.get('compatible', []))}")
            lines.append(f"Removed: {len(modules.get('removed', []))}")
            lines.append(f"Custom: {len(modules.get('custom_modules', []))}")
            lines.append("")

        if 'data' in migration_data:
            data = migration_data['data']
            lines.append("Data Migration:")
            for entity, stats in data.items():
                if isinstance(stats, dict) and 'total' in stats:
                    lines.append(f"  {entity}: {stats['migrated']}/{stats['total']}")
            lines.append("")

        if 'validation' in migration_data:
            validation = migration_data['validation']
            lines.append(f"Validation Status: {validation.get('overall_status', 'unknown')}")
            lines.append("")

        return "\n".join(lines)

    @staticmethod
    def generate_detailed_report(migration_data: Dict[str, Any]) -> str:
        """Generate detailed report"""
        lines = []

        lines.append("DETAILED MIGRATION REPORT")
        lines.append("=" * 80)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        # Add sections for each data type
        for section, data in migration_data.items():
            lines.append(f"\n{section.upper()}")
            lines.append("-" * 80)
            lines.append(json.dumps(data, indent=2, default=str))

        return "\n".join(lines)
