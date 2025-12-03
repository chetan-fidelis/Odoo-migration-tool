# Odoo Migration Tool (13 → 18) - Complete Documentation Index

## Overview

The Odoo Migration Tool is a comprehensive solution for migrating Odoo 13 databases and custom code to Odoo 18. It handles database migration, module compatibility checking, data validation, and code analysis.

**Version:** 1.0.0  
**Target Versions:** Odoo 13 → Odoo 18  
**Language:** Python 3.8+  
**Database:** PostgreSQL 10+

---

## Quick Navigation

### For First-Time Users
1. Start with **[README.md](README.md)** - Quick overview and basic usage
2. Follow **[INSTALLATION.md](INSTALLATION.md)** - Setup instructions
3. Review **[MIGRATION_GUIDE.md](MIGRATION_GUIDE.md)** - Step-by-step migration process

### For Experienced Users
1. Check **[FEATURES.md](FEATURES.md)** - Complete feature list
2. Review **[config.yaml](config.yaml)** - Configuration options
3. Run `python migration_tool.py --help` - Command-line help

### For Troubleshooting
1. Consult **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and solutions
2. Check **migration.log** - Detailed execution logs
3. Review **migration_report_*.txt** - Migration results

---

## Documentation Files

### Core Documentation

| File | Purpose | Audience |
|------|---------|----------|
| **README.md** | Quick start guide and overview | Everyone |
| **INSTALLATION.md** | Installation and setup instructions | New users |
| **MIGRATION_GUIDE.md** | Step-by-step migration process | Migration operators |
| **FEATURES.md** | Complete feature documentation | Technical users |
| **TROUBLESHOOTING.md** | Common issues and solutions | Problem solvers |
| **INDEX.md** | This file - documentation index | Everyone |

### Configuration Files

| File | Purpose |
|------|---------|
| **config.yaml** | Main configuration file (edit with your database details) |
| **requirements.txt** | Python package dependencies |

### Python Modules

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| **migration_tool.py** | Main orchestrator | `OdooMigrationTool` |
| **database_handler.py** | Database operations | `DatabaseHandler` |
| **module_compatibility.py** | Module compatibility checking | `ModuleCompatibilityChecker` |
| **data_migrator.py** | Data migration logic | `DataMigrator` |
| **code_migrator.py** | Code analysis and migration | `CodeMigrator` |
| **validation.py** | Validation and verification | `MigrationValidator` |
| **utils.py** | Utility functions | `MigrationUtils`, `VersionMapper`, `DataValidator`, `ReportGenerator` |

### Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| **quick_start.py** | Interactive setup wizard | `python quick_start.py` |
| **test_migration.py** | Unit tests | `python -m unittest test_migration.py` |

---

## Feature Summary

### Database Migration
- ✅ User accounts and authentication
- ✅ Partners/customers
- ✅ Products and catalog
- ✅ Sales orders
- ✅ Purchase orders
- ✅ Accounting entries
- ✅ Inventory data

### Module Compatibility
- ✅ Removed module detection
- ✅ Renamed module mapping
- ✅ Dependency validation
- ✅ Custom module identification

### Code Analysis
- ✅ Python code scanning
- ✅ XML view analysis
- ✅ Manifest file checking
- ✅ API change detection

### Data Validation
- ✅ Pre-migration checks
- ✅ Data integrity validation
- ✅ Record count verification
- ✅ Relationship validation
- ✅ Post-migration checks

### Additional Features
- ✅ Automatic backup
- ✅ Comprehensive reporting
- ✅ Detailed logging
- ✅ Error handling and recovery
- ✅ Dry-run mode

---

## Getting Started

### 1. Installation (5 minutes)
```bash
# Install Python dependencies
pip install -r requirements.txt

# Verify installation
python -m unittest test_migration.py
```

### 2. Configuration (5 minutes)
```bash
# Interactive setup
python quick_start.py

# Or edit config.yaml manually
nano config.yaml
```

### 3. Pre-Migration Check (5 minutes)
```bash
# Check module compatibility
python migration_tool.py check-compatibility --config config.yaml

# Scan custom code
python migration_tool.py scan-code --config config.yaml /path/to/custom/modules
```

### 4. Run Migration (30-60 minutes depending on database size)
```bash
# Full migration
python migration_tool.py migrate --config config.yaml --code-path /path/to/custom/modules
```

### 5. Verify Results (10 minutes)
- Review migration_report_*.txt
- Check migration.log for errors
- Validate data in target database

---

## Command Reference

### Main Commands

```bash
# Full migration
python migration_tool.py migrate --config config.yaml

# With custom code analysis
python migration_tool.py migrate --config config.yaml --code-path /path/to/modules

# Dry-run (no actual changes)
python migration_tool.py migrate --config config.yaml --dry-run

# Check module compatibility only
python migration_tool.py check-compatibility --config config.yaml

# Scan custom code only
python migration_tool.py scan-code --config config.yaml /path/to/modules

# Interactive setup
python quick_start.py
```

### Options

| Option | Description | Example |
|--------|-------------|---------|
| `--config` | Configuration file path | `--config config.yaml` |
| `--code-path` | Path to custom modules | `--code-path /path/to/modules` |
| `--dry-run` | Test without making changes | `--dry-run` |

---

## Configuration Guide

### Essential Settings

```yaml
source:
  host: localhost          # Source database host
  port: 5432             # PostgreSQL port
  database: odoo13_db    # Odoo 13 database name
  user: odoo             # Database user
  password: password     # Database password

target:
  host: localhost        # Target database host
  port: 5432            # PostgreSQL port
  database: odoo18_db   # Odoo 18 database name
  user: odoo            # Database user
  password: password    # Database password
```

### Migration Options

```yaml
migration:
  backup_before_migration: true    # Create backup before migration
  backup_path: ./backups           # Where to store backups
  dry_run: false                   # Test without changes
  parallel_workers: 4              # Number of parallel workers
  chunk_size: 1000                 # Records per batch
```

### Data Migration

```yaml
data_migration:
  migrate_users: true              # Migrate user accounts
  migrate_partners: true           # Migrate customers/vendors
  migrate_products: true           # Migrate product catalog
  migrate_sales: true              # Migrate sales orders
  migrate_purchases: true          # Migrate purchase orders
  migrate_accounting: true         # Migrate accounting entries
  migrate_inventory: true          # Migrate inventory data
```

---

## Output Files

### Generated During Migration

| File | Description |
|------|-------------|
| **migration.log** | Detailed execution log |
| **migration_report_YYYYMMDD_HHMMSS.txt** | Comprehensive migration report |
| **backups/odoo13_db_backup_YYYYMMDD_HHMMSS.sql** | Database backup |

### Report Contents

- Module compatibility summary
- Data migration statistics
- Code analysis results
- Validation results
- Issues and recommendations
- Next steps

---

## Key Changes from Odoo 13 to 18

### Removed Modules
- `web_settings_dashboard` → Merged into web
- `web_diagram` → Use web_diagram_iot
- `web_tour` → Merged into web
- `board` → Merged into web
- `calendar_sms` → Merged into calendar

### API Changes
- Float field digits: `(16, 2)` → `"Account"`
- Decorators: `@api.multi`, `@api.one` deprecated
- Model changes: Review `_track` definitions

### XML View Changes
- Check for deprecated field widgets
- Review form/tree editable attributes
- Update search view filters

---

## Troubleshooting Quick Reference

### Database Connection Failed
- Verify PostgreSQL is running
- Check database credentials
- Ensure databases exist
- Check firewall rules

### Module Not Found
- Verify module is installed in source
- Check module name spelling
- Review dependencies

### Data Migration Failed
- Check migration.log for errors
- Verify data integrity in source
- Check for NULL values in required fields

### Custom Module Issues
- Review code analysis report
- Update deprecated API calls
- Check XML view syntax
- Verify module dependencies

**For detailed troubleshooting:** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

## Performance Tips

### For Large Databases

1. **Increase parallel workers:**
   ```yaml
   migration:
     parallel_workers: 8
   ```

2. **Increase chunk size:**
   ```yaml
   migration:
     chunk_size: 5000
   ```

3. **Optimize PostgreSQL:**
   - Increase `shared_buffers`
   - Increase `work_mem`
   - Run `VACUUM ANALYZE`

4. **Dedicate resources:**
   - Stop other applications
   - Close unnecessary programs
   - Use dedicated server if possible

---

## Security Considerations

1. **Protect configuration:**
   ```bash
   chmod 600 config.yaml
   ```

2. **Use strong passwords:**
   - Change default PostgreSQL password
   - Use complex database passwords

3. **Secure backups:**
   ```bash
   chmod 700 ./backups
   ```

4. **Limit database access:**
   - Restrict PostgreSQL to localhost
   - Use firewall rules
   - Implement VPN for remote access

---

## Support & Resources

### Documentation
- [README.md](README.md) - Quick start
- [INSTALLATION.md](INSTALLATION.md) - Setup guide
- [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) - Step-by-step guide
- [FEATURES.md](FEATURES.md) - Feature documentation
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Problem solving

### External Resources
- [Odoo Documentation](https://www.odoo.com/documentation/18.0/)
- [Odoo Migration Guide](https://www.odoo.com/documentation/18.0/administration/migrate.html)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

### Getting Help
1. Check migration.log for error details
2. Review TROUBLESHOOTING.md
3. Check code comments for implementation details
4. Review relevant documentation file

---

## Frequently Asked Questions

### Q: Can I migrate without creating a backup?
**A:** Yes, but not recommended. Set `backup_before_migration: false` in config.yaml, but always create manual backups first.

### Q: How long does migration take?
**A:** Depends on database size. Small databases: 30 minutes. Large databases: 1-2 hours. Very large databases: several hours.

### Q: Can I migrate custom modules?
**A:** The tool analyzes custom modules for compatibility issues. You'll need to update them manually based on the analysis report.

### Q: What if migration fails?
**A:** Check migration.log for error details. Use the backup to restore Odoo 13. Fix issues and retry.

### Q: Can I run migration multiple times?
**A:** Yes, but each run will overwrite previous data in target database. Use dry-run mode to test first.

### Q: Do I need to stop Odoo during migration?
**A:** Yes, stop both Odoo 13 and Odoo 18 servers before running migration.

### Q: Can I migrate to a remote database?
**A:** Yes, set the host in config.yaml. Ensure network connectivity and firewall rules allow access.

---

## Version History

### Version 1.0.0 (Current)
- Initial release
- Support for Odoo 13 → 18 migration
- Database migration
- Module compatibility checking
- Code analysis
- Data validation
- Comprehensive reporting

---

## License & Disclaimer

This migration tool is provided as-is for Odoo migrations. Always test in a non-production environment first. Create backups before running any migration. The tool is designed to assist with migration but may require manual intervention for custom code and complex scenarios.

---

## Next Steps

1. **Read README.md** for quick overview
2. **Follow INSTALLATION.md** for setup
3. **Review MIGRATION_GUIDE.md** for step-by-step process
4. **Check FEATURES.md** for detailed capabilities
5. **Keep TROUBLESHOOTING.md** handy for issues

---

**Last Updated:** 2024-12-01  
**Tool Version:** 1.0.0  
**Target Versions:** Odoo 13 → Odoo 18
