"""
Validation and verification for Odoo migration
"""
import logging
from typing import Dict, List, Tuple, Any
from database_handler import DatabaseHandler

logger = logging.getLogger(__name__)


class MigrationValidator:
    """Validates migration integrity and completeness"""

    def __init__(self, source_db: DatabaseHandler, target_db: DatabaseHandler):
        self.source_db = source_db
        self.target_db = target_db
        self.validation_results = {}

    def validate_all(self) -> Dict[str, Any]:
        """Run all validations"""
        logger.info("Starting comprehensive validation...")

        results = {
            'pre_migration': self.validate_pre_migration(),
            'data_integrity': self.validate_data_integrity(),
            'record_counts': self.validate_record_counts(),
            'relationships': self.validate_relationships(),
            'post_migration': self.validate_post_migration(),
            'overall_status': 'success'
        }

        # Check if any validation failed
        for key, value in results.items():
            if key != 'overall_status' and isinstance(value, dict):
                if not value.get('status', False):
                    results['overall_status'] = 'failed'

        return results

    def validate_pre_migration(self) -> Dict[str, Any]:
        """Validate source database before migration"""
        logger.info("Running pre-migration validation...")
        issues = []

        try:
            # Check if source database is accessible
            if not self.source_db.connection:
                issues.append("Source database not connected")
                return {'status': False, 'issues': issues}

            # Check for critical tables
            critical_tables = [
                'res_users', 'res_partner', 'ir_module_module',
                'product_product', 'sale_order', 'purchase_order'
            ]

            for table in critical_tables:
                if not self.source_db.table_exists(table):
                    issues.append(f"Critical table missing: {table}")

            # Check for data consistency
            user_count = self.source_db.get_record_count('res_users')
            if user_count == 0:
                issues.append("No users found in source database")

            return {
                'status': len(issues) == 0,
                'issues': issues,
                'user_count': user_count
            }

        except Exception as e:
            logger.error(f"Pre-migration validation failed: {e}")
            return {'status': False, 'issues': [str(e)]}

    def validate_data_integrity(self) -> Dict[str, Any]:
        """Validate data integrity"""
        logger.info("Validating data integrity...")
        issues = []

        try:
            # Check for orphaned records
            orphaned_issues = self._check_orphaned_records()
            issues.extend(orphaned_issues)

            # Check for duplicate records
            duplicate_issues = self._check_duplicates()
            issues.extend(duplicate_issues)

            # Check for NULL values in required fields
            null_issues = self._check_required_fields()
            issues.extend(null_issues)

            return {
                'status': len(issues) == 0,
                'issues': issues,
                'checks_performed': 3
            }

        except Exception as e:
            logger.error(f"Data integrity validation failed: {e}")
            return {'status': False, 'issues': [str(e)]}

    def validate_record_counts(self) -> Dict[str, Any]:
        """Validate record counts match between source and target"""
        logger.info("Validating record counts...")
        mismatches = []

        tables_to_check = [
            'res_users', 'res_partner', 'product_product',
            'sale_order', 'purchase_order', 'account_move'
        ]

        try:
            for table in tables_to_check:
                if not self.source_db.table_exists(table):
                    continue

                source_count = self.source_db.get_record_count(table)
                target_count = self.target_db.get_record_count(table)

                if source_count != target_count:
                    mismatches.append({
                        'table': table,
                        'source_count': source_count,
                        'target_count': target_count,
                        'difference': source_count - target_count
                    })

            return {
                'status': len(mismatches) == 0,
                'mismatches': mismatches,
                'tables_checked': len(tables_to_check)
            }

        except Exception as e:
            logger.error(f"Record count validation failed: {e}")
            return {'status': False, 'mismatches': []}

    def validate_relationships(self) -> Dict[str, Any]:
        """Validate foreign key relationships"""
        logger.info("Validating relationships...")
        issues = []

        try:
            # Check partner relationships in sales orders
            query = """
                SELECT COUNT(*) as count FROM sale_order so
                WHERE NOT EXISTS (SELECT 1 FROM res_partner rp WHERE rp.id = so.partner_id)
            """
            result = self.target_db.execute_query(query)
            if result and result[0]['count'] > 0:
                issues.append(f"Found {result[0]['count']} orphaned sales orders")

            # Check product relationships
            query = """
                SELECT COUNT(*) as count FROM sale_order_line sol
                WHERE NOT EXISTS (SELECT 1 FROM product_product pp WHERE pp.id = sol.product_id)
            """
            result = self.target_db.execute_query(query)
            if result and result[0]['count'] > 0:
                issues.append(f"Found {result[0]['count']} orphaned order lines")

            return {
                'status': len(issues) == 0,
                'issues': issues
            }

        except Exception as e:
            logger.error(f"Relationship validation failed: {e}")
            return {'status': False, 'issues': [str(e)]}

    def validate_post_migration(self) -> Dict[str, Any]:
        """Validate target database after migration"""
        logger.info("Running post-migration validation...")
        issues = []
        warnings = []

        try:
            # Check if target database is accessible
            if not self.target_db.connection:
                issues.append("Target database not connected")
                return {'status': False, 'issues': issues}

            # Check for required modules
            installed_modules = self.target_db.get_installed_modules()
            if not installed_modules:
                issues.append("No modules installed in target database")

            # Check for base module
            if 'base' not in installed_modules:
                issues.append("Base module not installed")

            # Check for web module
            if 'web' not in installed_modules:
                issues.append("Web module not installed")

            # Check for pending module upgrades/installs
            pending = self.target_db.execute_query(
                """
                SELECT COUNT(*) AS cnt FROM ir_module_module
                WHERE state IN ('to install','to upgrade')
                """
            )
            if pending and pending[0].get('cnt', 0) > 0:
                warnings.append(f"There are {pending[0]['cnt']} modules pending install/upgrade")

            # Check server errors in logs (recent entries)
            try:
                recent_errors = self.target_db.execute_query(
                    """
                    SELECT COUNT(*) AS cnt FROM ir_logging
                    WHERE create_date > NOW() - INTERVAL '1 day'
                      AND type = 'server' AND level IN ('ERROR','CRITICAL')
                    """
                )
                if recent_errors and recent_errors[0]['cnt'] > 0:
                    warnings.append(f"Detected {recent_errors[0]['cnt']} server error logs in last 24h")
            except Exception:
                # ir_logging might not be present depending on config
                pass

            # Known migration sanity: account_invoice -> account_move
            try:
                if self.target_db.table_exists('account_move') is False:
                    issues.append("Table 'account_move' not found (required in v14+)")
                # If legacy table still exists with rows, warn
                if self.target_db.table_exists('account_invoice'):
                    inv_cnt = self.target_db.get_record_count('account_invoice')
                    if inv_cnt > 0:
                        warnings.append(
                            f"Legacy table 'account_invoice' has {inv_cnt} rows; ensure data was merged into account_move"
                        )
            except Exception as e:
                logger.warning(f"Account move/invoice validation skipped: {e}")

            return {
                'status': len(issues) == 0,
                'issues': issues,
                'warnings': warnings,
                'installed_modules': len(installed_modules)
            }

        except Exception as e:
            logger.error(f"Post-migration validation failed: {e}")
            return {'status': False, 'issues': [str(e)]}

    def _check_orphaned_records(self) -> List[str]:
        """Check for orphaned records"""
        issues = []

        try:
            # Check for users with invalid company
            query = """
                SELECT COUNT(*) as count FROM res_users ru
                WHERE company_id IS NOT NULL AND NOT EXISTS 
                (SELECT 1 FROM res_company rc WHERE rc.id = ru.company_id)
            """
            result = self.source_db.execute_query(query)
            if result and result[0]['count'] > 0:
                issues.append(f"Found {result[0]['count']} users with invalid company")

        except Exception as e:
            logger.warning(f"Orphaned record check failed: {e}")

        return issues

    def _check_duplicates(self) -> List[str]:
        """Check for duplicate records"""
        issues = []

        try:
            # Check for duplicate partners
            query = """
                SELECT name, COUNT(*) as count FROM res_partner
                GROUP BY name HAVING COUNT(*) > 1
            """
            results = self.source_db.execute_query(query)
            if results:
                issues.append(f"Found {len(results)} duplicate partner names")

        except Exception as e:
            logger.warning(f"Duplicate check failed: {e}")

        return issues

    def _check_required_fields(self) -> List[str]:
        """Check for NULL values in required fields"""
        issues = []

        try:
            # Check for users without login
            query = """
                SELECT COUNT(*) as count FROM res_users WHERE login IS NULL
            """
            result = self.source_db.execute_query(query)
            if result and result[0]['count'] > 0:
                issues.append(f"Found {result[0]['count']} users without login")

            # Check for partners without name
            query = """
                SELECT COUNT(*) as count FROM res_partner WHERE name IS NULL
            """
            result = self.source_db.execute_query(query)
            if result and result[0]['count'] > 0:
                issues.append(f"Found {result[0]['count']} partners without name")

        except Exception as e:
            logger.warning(f"Required field check failed: {e}")

        return issues

    def generate_validation_report(self) -> str:
        """Generate validation report"""
        results = self.validation_results
        lines = []

        lines.append("=" * 70)
        lines.append("MIGRATION VALIDATION REPORT")
        lines.append("=" * 70)
        lines.append("")

        lines.append(f"Overall Status: {results.get('overall_status', 'unknown').upper()}")
        lines.append("")

        if 'pre_migration' in results:
            pre = results['pre_migration']
            lines.append(f"Pre-Migration Validation: {'PASSED' if pre.get('status') else 'FAILED'}")
            if pre.get('issues'):
                for issue in pre['issues']:
                    lines.append(f"  - {issue}")
            lines.append("")

        if 'data_integrity' in results:
            di = results['data_integrity']
            lines.append(f"Data Integrity: {'PASSED' if di.get('status') else 'FAILED'}")
            if di.get('issues'):
                for issue in di['issues']:
                    lines.append(f"  - {issue}")
            lines.append("")

        if 'record_counts' in results:
            rc = results['record_counts']
            lines.append(f"Record Count Validation: {'PASSED' if rc.get('status') else 'FAILED'}")
            if rc.get('mismatches'):
                for mismatch in rc['mismatches']:
                    lines.append(f"  - {mismatch['table']}: {mismatch['source_count']} → {mismatch['target_count']}")
            lines.append("")

        if 'relationships' in results:
            rel = results['relationships']
            lines.append(f"Relationship Validation: {'PASSED' if rel.get('status') else 'FAILED'}")
            if rel.get('issues'):
                for issue in rel['issues']:
                    lines.append(f"  - {issue}")
            lines.append("")

        if 'post_migration' in results:
            post = results['post_migration']
            lines.append(f"Post-Migration Validation: {'PASSED' if post.get('status') else 'FAILED'}")
            if post.get('issues'):
                for issue in post['issues']:
                    lines.append(f"  - {issue}")
            lines.append("")

        return "\n".join(lines)
