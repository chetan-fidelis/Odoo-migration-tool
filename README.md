# Odoo Migration Tool (13 → 18)

A comprehensive tool for migrating Odoo 13 databases and custom code to Odoo 18. This tool handles database migration, module compatibility checking, data transformation, and code analysis.

## Features

### 1. **Database Migration**
- Migrate users and authentication data
- Transfer partner/customer information
- Migrate product catalog
- Transfer sales orders and line items
- Migrate purchase orders
- Migrate accounting journal entries
- Transfer inventory data

### 2. **Module Compatibility Checking**
- Identify removed modules in Odoo 18
- Detect renamed modules
- Check module dependencies
- Flag modules requiring updates
- Identify custom modules for manual review

### 3. **Code Analysis & Migration**
- Scan Python files for deprecated patterns
- Analyze XML views for compatibility issues
- Check manifest files for required updates
- Identify API changes needed
- Generate migration recommendations

### 4. **Data Validation**
- Pre-migration database checks
- Data integrity validation
- Record count verification
- Foreign key relationship validation
- Post-migration verification

### 5. **Backup & Recovery**
- Automatic database backup before migration
- Timestamped backup files
- Easy recovery options

## Installation

### Prerequisites
- Python 3.8+
- PostgreSQL client tools (pg_dump)
- Access to both Odoo 13 and Odoo 18 databases

### Setup

1. Clone or download the migration tool
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure the tool by editing `config.yaml`

## Configuration

Edit `config.yaml` to set up your migration:

```yaml
# Source Odoo 13 Database
source:
  host: localhost
  port: 5432
  database: odoo13_db
  user: odoo
  password: password

# Target Odoo 18 Database
target:
  host: localhost
  port: 5432
  database: odoo18_db
  user: odoo
  password: password

# Migration Settings
migration:
  backup_before_migration: true
  backup_path: ./backups
  log_path: ./logs
  dry_run: false
  parallel_workers: 4
  chunk_size: 1000

# Data Migration Options
data_migration:
  migrate_users: true
  migrate_partners: true
  migrate_products: true
  migrate_sales: true
  migrate_purchases: true
  migrate_accounting: true
  migrate_inventory: true
  migrate_custom_data: true

# Code Migration
code_migration:
  convert_python_code: true
  update_xml_manifests: true
  migrate_views: true
  migrate_workflows: true
  migrate_security_rules: true

# Validation
validation:
  run_pre_migration_checks: true
  run_post_migration_checks: true
  validate_data_integrity: true
  compare_record_counts: true
```

## Usage

### Full Migration

Run complete migration from Odoo 13 to 18:

```bash
python migration_tool.py migrate --config config.yaml
```

With custom code analysis:

```bash
python migration_tool.py migrate --config config.yaml --code-path /path/to/custom/modules
```

Dry-run mode (no actual changes):

```bash
python migration_tool.py migrate --config config.yaml --dry-run
```

### Check Module Compatibility Only

```bash
python migration_tool.py check-compatibility --config config.yaml
```

### Scan Custom Code

```bash
python migration_tool.py scan-code --config config.yaml /path/to/custom/modules
```

## Migration Process

### Phase 1: Pre-Migration
1. Database connectivity verification
2. Backup creation
3. Module compatibility check
4. Data integrity validation

### Phase 2: Data Migration
1. User data migration
2. Partner/customer data migration
3. Product catalog migration
4. Sales order migration
5. Purchase order migration
6. Accounting entries migration
7. Inventory data migration

### Phase 3: Code Analysis
1. Python file scanning
2. XML view analysis
3. Manifest file checking
4. API change detection

### Phase 4: Validation
1. Record count verification
2. Data integrity checks
3. Relationship validation
4. Post-migration verification

### Phase 5: Reporting
1. Comprehensive migration report
2. Issue identification
3. Recommendations for next steps

## Key Changes from Odoo 13 to 18

### Removed Modules
- `web_settings_dashboard` → Merged into web module
- `web_diagram` → Use web_diagram_iot
- `web_tour` → Merged into web module
- `board` → Merged into web module
- `calendar_sms` → Merged into calendar

### API Changes
- Float field digits: `fields.Float(digits=(16, 2))` → `fields.Float(digits="Account")`
- Decorators: `@api.multi` and `@api.one` deprecated
- Model changes: Review `_track` definitions

### XML View Changes
- Check for deprecated field widgets
- Review form/tree editable attributes
- Update search view filters

## Output Files

The migration tool generates:

1. **migration.log** - Detailed migration log
2. **migration_report_YYYYMMDD_HHMMSS.txt** - Comprehensive migration report
3. **backups/** - Database backups (if enabled)

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running
- Check database credentials in config.yaml
- Ensure databases exist and are accessible
- Check firewall rules for port 5432

### Migration Failures
- Review migration.log for detailed error messages
- Check data integrity in source database
- Verify sufficient disk space for backups
- Ensure custom modules are compatible

### Data Mismatches
- Run validation checks separately
- Review orphaned records
- Check for duplicate data
- Verify foreign key relationships

## Manual Steps After Migration

1. **Update Custom Modules**
   - Review code analysis report
   - Update deprecated API calls
   - Test custom functionality

2. **Configure Odoo 18**
   - Set up company information
   - Configure accounting settings
   - Set up warehouse configuration
   - Configure email and integrations

3. **Testing**
   - Test all critical workflows
   - Verify data accuracy
   - Test custom reports
   - Perform user acceptance testing

4. **Cutover**
   - Schedule maintenance window
   - Final backup of Odoo 13
   - Run final migration
   - Verify all data
   - Switch users to Odoo 18

## Support & Documentation

For more information:
- [Odoo Migration Guide](https://www.odoo.com/documentation/18.0/administration/migrate.html)
- [Odoo API Documentation](https://www.odoo.com/documentation/18.0/developer/reference.html)
- Check migration.log for detailed execution logs

## License

This migration tool is provided as-is for Odoo migrations.

## Disclaimer

Always test migrations in a non-production environment first. Create backups before running any migration. The tool is designed to assist with migration but may require manual intervention for custom code and complex scenarios.
