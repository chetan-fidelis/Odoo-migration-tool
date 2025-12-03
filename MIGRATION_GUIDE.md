# Odoo 13 to 18 Migration Guide

## Overview

This guide provides step-by-step instructions for migrating from Odoo 13 to Odoo 18 using the Odoo Migration Tool.

## Pre-Migration Checklist

- [ ] Backup all Odoo 13 databases
- [ ] Document all custom modules and their functionality
- [ ] List all third-party modules in use
- [ ] Identify custom code and customizations
- [ ] Plan maintenance window
- [ ] Notify users of migration schedule
- [ ] Test migration in non-production environment
- [ ] Prepare rollback plan

## Step 1: Prepare Odoo 18 Environment

### 1.1 Install Odoo 18
```bash
# Install Odoo 18 from source or using package manager
# Ensure PostgreSQL is installed and running
```

### 1.2 Create Target Database
```bash
# Create empty Odoo 18 database
createdb -U postgres odoo18_db
```

### 1.3 Initialize Odoo 18
```bash
# Initialize database with base modules
odoo-bin -d odoo18_db -i base,web --without-demo
```

## Step 2: Configure Migration Tool

### 2.1 Edit config.yaml

Update database connection details:
```yaml
source:
  host: localhost
  port: 5432
  database: odoo13_db
  user: odoo
  password: your_password

target:
  host: localhost
  port: 5432
  database: odoo18_db
  user: odoo
  password: your_password
```

### 2.2 Configure Migration Options

Enable/disable specific data migrations:
```yaml
data_migration:
  migrate_users: true
  migrate_partners: true
  migrate_products: true
  migrate_sales: true
  migrate_purchases: true
  migrate_accounting: true
  migrate_inventory: true
```

## Step 3: Run Pre-Migration Checks

### 3.1 Check Module Compatibility
```bash
python migration_tool.py check-compatibility --config config.yaml
```

Review the output for:
- Removed modules that need replacement
- Renamed modules
- Custom modules requiring updates

### 3.2 Scan Custom Code
```bash
python migration_tool.py scan-code --config config.yaml /path/to/custom/modules
```

Review issues found:
- Deprecated API usage
- Removed methods
- XML view changes needed

## Step 4: Execute Migration

### 4.1 Full Migration
```bash
python migration_tool.py migrate --config config.yaml --code-path /path/to/custom/modules
```

Monitor the process:
- Watch for errors in console output
- Check migration.log for detailed information
- Verify backup was created successfully

### 4.2 Migration Phases

The tool will execute:

1. **Database Connection** - Verify connectivity to both databases
2. **Backup Creation** - Create backup of Odoo 13 database
3. **Module Compatibility Check** - Identify compatibility issues
4. **Data Migration** - Migrate all data entities
5. **Code Analysis** - Analyze custom code
6. **Validation** - Verify migration integrity
7. **Report Generation** - Create comprehensive report

## Step 5: Post-Migration Tasks

### 5.1 Review Migration Report

Check `migration_report_*.txt` for:
- Removed modules that need handling
- Custom modules requiring updates
- Data migration statistics
- Validation results
- Issues and recommendations

### 5.2 Update Custom Modules

For each custom module:

1. **Update Manifest**
   ```python
   {
       'name': 'My Custom Module',
       'version': '18.0.1.0.0',  # Update version
       'depends': ['base', 'web'],  # Update dependencies
       'installable': True,
   }
   ```

2. **Update Python Code**
   - Replace deprecated decorators
   - Update API calls
   - Fix field definitions
   - Update model methods

3. **Update XML Views**
   - Check for deprecated attributes
   - Update field widgets
   - Verify view structure

### 5.3 Install Custom Modules

```bash
# Copy updated modules to Odoo 18 addons directory
cp -r /path/to/custom/modules /path/to/odoo18/addons/

# Install modules via Odoo interface or CLI
odoo-bin -d odoo18_db -i custom_module1,custom_module2 --without-demo
```

### 5.4 Configure Odoo 18

1. **Company Settings**
   - Set company name and details
   - Configure company address
   - Set up company logo

2. **Accounting Configuration**
   - Set up chart of accounts
   - Configure tax settings
   - Set up payment methods
   - Configure bank accounts

3. **Warehouse Configuration**
   - Set up warehouse locations
   - Configure stock locations
   - Set up inventory valuation method

4. **Email Configuration**
   - Configure outgoing mail server
   - Set up email templates
   - Configure notifications

5. **Integration Setup**
   - Reconnect external integrations
   - Update API credentials
   - Test integrations

## Step 6: Testing

### 6.1 Data Verification

```bash
# Check record counts
SELECT COUNT(*) FROM res_partner;
SELECT COUNT(*) FROM product_product;
SELECT COUNT(*) FROM sale_order;
SELECT COUNT(*) FROM account_move;
```

### 6.2 Functional Testing

- [ ] Test user login
- [ ] Test partner creation/update
- [ ] Test product management
- [ ] Test sales order workflow
- [ ] Test purchase order workflow
- [ ] Test accounting entries
- [ ] Test inventory management
- [ ] Test custom reports
- [ ] Test custom workflows

### 6.3 User Acceptance Testing

- [ ] Have key users test critical workflows
- [ ] Verify data accuracy
- [ ] Test custom features
- [ ] Performance testing
- [ ] Security testing

## Step 7: Cutover

### 7.1 Final Backup

```bash
# Create final backup of Odoo 13
pg_dump -U postgres odoo13_db > odoo13_final_backup.sql

# Create backup of Odoo 18
pg_dump -U postgres odoo18_db > odoo18_backup.sql
```

### 7.2 Maintenance Window

1. Notify all users of maintenance
2. Stop Odoo 13 server
3. Run final migration
4. Verify all data
5. Start Odoo 18 server
6. Notify users of completion

### 7.3 Verification

- [ ] All users can login
- [ ] All data is accessible
- [ ] Reports are working
- [ ] Integrations are functioning
- [ ] Performance is acceptable

## Troubleshooting

### Issue: Database Connection Failed

**Solution:**
- Verify PostgreSQL is running
- Check database credentials
- Ensure databases exist
- Check firewall rules for port 5432

### Issue: Module Not Found

**Solution:**
- Check module name spelling
- Verify module is installed in source database
- Check module dependencies
- Review migration report for removed modules

### Issue: Data Migration Failed

**Solution:**
- Check migration.log for error details
- Verify data integrity in source database
- Check for NULL values in required fields
- Review foreign key relationships

### Issue: Custom Module Not Working

**Solution:**
- Review code analysis report
- Update deprecated API calls
- Check XML view syntax
- Verify module dependencies
- Test in development environment

### Issue: Performance Issues

**Solution:**
- Analyze query performance
- Check database indexes
- Review custom code for inefficiencies
- Consider database optimization

## Rollback Procedure

If migration fails:

1. **Stop Odoo 18**
   ```bash
   systemctl stop odoo18
   ```

2. **Restore Odoo 13 Database**
   ```bash
   psql -U postgres < odoo13_backup.sql
   ```

3. **Start Odoo 13**
   ```bash
   systemctl start odoo13
   ```

4. **Investigate Issues**
   - Review migration.log
   - Check error messages
   - Fix issues
   - Re-run migration

## Key Changes in Odoo 18

### Removed Modules
- web_settings_dashboard
- web_diagram
- web_tour
- board
- calendar_sms

### Renamed Modules
- web_diagram → web_diagram_iot
- hr_org_chart → hr
- calendar_sms → calendar

### API Changes
- Float field digits: Use "Account" instead of (16, 2)
- Decorators: @api.multi and @api.one deprecated
- Model changes: Review _track definitions

### UI Changes
- New web interface
- Updated form/tree views
- New search interface
- Updated field widgets

## Performance Optimization

### After Migration

1. **Database Optimization**
   ```sql
   VACUUM ANALYZE;
   REINDEX DATABASE odoo18_db;
   ```

2. **Index Creation**
   - Create indexes on frequently searched fields
   - Analyze query performance
   - Optimize slow queries

3. **Caching Configuration**
   - Configure Redis for caching
   - Set up session caching
   - Optimize memory usage

## Support Resources

- [Odoo Documentation](https://www.odoo.com/documentation/18.0/)
- [Odoo Migration Guide](https://www.odoo.com/documentation/18.0/administration/migrate.html)
- [Odoo API Reference](https://www.odoo.com/documentation/18.0/developer/reference.html)
- Migration tool logs in `migration.log`

## Conclusion

Following this guide should result in a successful migration from Odoo 13 to Odoo 18. Always test in a non-production environment first and maintain backups throughout the process.
