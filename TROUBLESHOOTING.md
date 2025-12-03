# Odoo Migration Tool - Troubleshooting Guide

## Common Issues & Solutions

### Database Connection Issues

#### Issue: "Failed to connect to source database"

**Symptoms:**
- Connection timeout
- Authentication failed
- Database not found

**Solutions:**

1. **Verify PostgreSQL is running:**
   ```bash
   # Linux
   sudo systemctl status postgresql
   
   # Windows
   sc query postgresql-x64-14
   ```

2. **Check database credentials:**
   ```bash
   # Test connection manually
   psql -h localhost -U odoo -d odoo13_db
   ```

3. **Verify database exists:**
   ```bash
   psql -U postgres -l | grep odoo13_db
   ```

4. **Check firewall rules:**
   - Ensure port 5432 is accessible
   - Check firewall configuration
   - Verify network connectivity

5. **Update config.yaml:**
   ```yaml
   source:
     host: localhost      # Verify correct host
     port: 5432          # Verify correct port
     database: odoo13_db # Verify database name
     user: odoo          # Verify username
     password: password  # Verify password
   ```

#### Issue: "Connection refused"

**Solutions:**
- PostgreSQL service not running
- Wrong host or port
- PostgreSQL not listening on network interface
- Firewall blocking connection

#### Issue: "Authentication failed"

**Solutions:**
- Wrong username or password
- User doesn't have database access
- User role permissions insufficient

### Data Migration Issues

#### Issue: "User migration failed"

**Symptoms:**
- Users not migrated
- Partial user migration
- Error in migration log

**Solutions:**

1. **Check source database:**
   ```sql
   SELECT COUNT(*) FROM res_users;
   SELECT * FROM res_users WHERE login IS NULL;
   ```

2. **Verify required fields:**
   - Ensure all users have login
   - Check password hashes
   - Verify email addresses

3. **Check target database permissions:**
   - Verify user has INSERT permission
   - Check table constraints
   - Review foreign key relationships

4. **Review migration log:**
   ```bash
   tail -f migration.log | grep "user"
   ```

#### Issue: "Partner migration failed"

**Symptoms:**
- Partners not migrated
- Duplicate partner errors
- Missing partner data

**Solutions:**

1. **Check for duplicates:**
   ```sql
   SELECT name, COUNT(*) FROM res_partner 
   GROUP BY name HAVING COUNT(*) > 1;
   ```

2. **Verify data integrity:**
   ```sql
   SELECT * FROM res_partner WHERE name IS NULL;
   SELECT * FROM res_partner WHERE email IS NULL AND customer = true;
   ```

3. **Check foreign keys:**
   ```sql
   SELECT * FROM res_partner WHERE country_id NOT IN 
   (SELECT id FROM res_country);
   ```

#### Issue: "Product migration failed"

**Symptoms:**
- Products not migrated
- Missing product data
- Pricing issues

**Solutions:**

1. **Verify product data:**
   ```sql
   SELECT COUNT(*) FROM product_product;
   SELECT * FROM product_product WHERE name IS NULL;
   ```

2. **Check product categories:**
   ```sql
   SELECT * FROM product_category;
   SELECT * FROM product_product WHERE categ_id NOT IN 
   (SELECT id FROM product_category);
   ```

3. **Review pricing:**
   ```sql
   SELECT * FROM product_product WHERE list_price < 0;
   SELECT * FROM product_product WHERE standard_price < 0;
   ```

#### Issue: "Sales order migration failed"

**Symptoms:**
- Orders not migrated
- Order lines missing
- Amount calculations wrong

**Solutions:**

1. **Check order data:**
   ```sql
   SELECT COUNT(*) FROM sale_order;
   SELECT * FROM sale_order WHERE partner_id NOT IN 
   (SELECT id FROM res_partner);
   ```

2. **Verify order lines:**
   ```sql
   SELECT * FROM sale_order_line WHERE product_id NOT IN 
   (SELECT id FROM product_product);
   ```

3. **Check order amounts:**
   ```sql
   SELECT id, name, amount_total FROM sale_order 
   WHERE amount_total < 0;
   ```

### Module Compatibility Issues

#### Issue: "Module not found"

**Symptoms:**
- Module compatibility check fails
- Module not detected
- Dependency errors

**Solutions:**

1. **Verify module is installed:**
   ```sql
   SELECT * FROM ir_module_module WHERE name = 'module_name';
   ```

2. **Check module state:**
   ```sql
   SELECT name, state FROM ir_module_module 
   WHERE name = 'module_name';
   ```

3. **Review module dependencies:**
   ```sql
   SELECT * FROM ir_module_dependency 
   WHERE module_id = (SELECT id FROM ir_module_module 
   WHERE name = 'module_name');
   ```

#### Issue: "Removed module still referenced"

**Symptoms:**
- Migration fails due to removed module
- Custom code references removed module
- Dependency errors

**Solutions:**

1. **Identify references:**
   ```bash
   grep -r "web_settings_dashboard" /path/to/custom/modules
   ```

2. **Update custom code:**
   - Remove references to removed modules
   - Update dependencies in __manifest__.py
   - Replace with equivalent modules

3. **Update manifest files:**
   ```python
   # Old
   'depends': ['base', 'web_settings_dashboard'],
   
   # New
   'depends': ['base', 'web'],
   ```

#### Issue: "Custom module not compatible"

**Symptoms:**
- Custom module migration fails
- Code analysis shows many issues
- Module won't install

**Solutions:**

1. **Review code analysis report:**
   - Check for deprecated API usage
   - Identify removed methods
   - Review XML view changes

2. **Update Python code:**
   ```python
   # Old
   @api.multi
   def my_method(self):
       pass
   
   # New
   def my_method(self):
       pass
   ```

3. **Update XML views:**
   - Check for deprecated attributes
   - Update field widgets
   - Verify view structure

4. **Test module:**
   ```bash
   odoo-bin -d odoo18_db -i custom_module --without-demo
   ```

### Code Migration Issues

#### Issue: "Deprecated decorator found"

**Symptoms:**
- Code analysis shows @api.multi/@api.one
- Module won't install
- Method errors

**Solutions:**

1. **Replace decorators:**
   ```python
   # Old
   @api.multi
   def method(self):
       pass
   
   # New
   def method(self):
       pass
   ```

2. **Update method calls:**
   - Remove ensure_one() calls if not needed
   - Update self references
   - Check method logic

#### Issue: "Float field digits error"

**Symptoms:**
- Field definition error
- Accounting field issues
- Precision problems

**Solutions:**

1. **Update field definition:**
   ```python
   # Old
   amount = fields.Float(digits=(16, 2))
   
   # New
   amount = fields.Float(digits="Account")
   ```

2. **For custom precision:**
   ```python
   amount = fields.Float(digits=(16, 3))  # Still valid
   ```

#### Issue: "XML view error"

**Symptoms:**
- View won't load
- Field widget error
- View structure error

**Solutions:**

1. **Check view syntax:**
   ```bash
   xmllint --noout /path/to/view.xml
   ```

2. **Update deprecated widgets:**
   ```xml
   <!-- Old -->
   <field name="field_name" widget="web_settings_dashboard"/>
   
   <!-- New -->
   <field name="field_name" widget="web"/>
   ```

3. **Verify field references:**
   - Ensure fields exist in model
   - Check field types
   - Verify field names

### Validation Issues

#### Issue: "Record count mismatch"

**Symptoms:**
- Validation fails
- Source and target counts differ
- Data loss suspected

**Solutions:**

1. **Compare counts:**
   ```sql
   -- Source
   SELECT COUNT(*) FROM table_name;
   
   -- Target
   SELECT COUNT(*) FROM table_name;
   ```

2. **Find missing records:**
   ```sql
   -- Find records in source but not in target
   SELECT * FROM source_table 
   WHERE id NOT IN (SELECT id FROM target_table);
   ```

3. **Investigate differences:**
   - Check for filtering in migration
   - Verify data types match
   - Review migration logic

#### Issue: "Orphaned records detected"

**Symptoms:**
- Validation shows orphaned records
- Foreign key errors
- Data integrity issues

**Solutions:**

1. **Identify orphaned records:**
   ```sql
   SELECT * FROM sale_order 
   WHERE partner_id NOT IN (SELECT id FROM res_partner);
   ```

2. **Clean up orphaned records:**
   ```sql
   DELETE FROM sale_order 
   WHERE partner_id NOT IN (SELECT id FROM res_partner);
   ```

3. **Verify referential integrity:**
   - Check all foreign keys
   - Review constraints
   - Validate relationships

#### Issue: "Data integrity check failed"

**Symptoms:**
- Validation fails
- NULL values in required fields
- Duplicate records

**Solutions:**

1. **Check NULL values:**
   ```sql
   SELECT * FROM res_users WHERE login IS NULL;
   SELECT * FROM res_partner WHERE name IS NULL;
   ```

2. **Find duplicates:**
   ```sql
   SELECT name, COUNT(*) FROM res_partner 
   GROUP BY name HAVING COUNT(*) > 1;
   ```

3. **Clean up data:**
   - Remove duplicates
   - Fill NULL values
   - Verify data quality

### Performance Issues

#### Issue: "Migration taking too long"

**Symptoms:**
- Slow data migration
- High CPU/memory usage
- Timeout errors

**Solutions:**

1. **Increase parallel workers:**
   ```yaml
   migration:
     parallel_workers: 8  # Increase from 4
   ```

2. **Adjust chunk size:**
   ```yaml
   migration:
     chunk_size: 5000  # Increase from 1000
   ```

3. **Check system resources:**
   - Monitor CPU usage
   - Check available memory
   - Review disk I/O

4. **Optimize database:**
   ```sql
   VACUUM ANALYZE;
   REINDEX DATABASE odoo13_db;
   ```

#### Issue: "Out of memory error"

**Symptoms:**
- Process killed
- Memory exceeded
- System freeze

**Solutions:**

1. **Reduce chunk size:**
   ```yaml
   migration:
     chunk_size: 500  # Reduce from 1000
   ```

2. **Reduce parallel workers:**
   ```yaml
   migration:
     parallel_workers: 2  # Reduce from 4
   ```

3. **Increase system memory:**
   - Add more RAM
   - Close other applications
   - Increase swap space

### Backup & Recovery Issues

#### Issue: "Backup failed"

**Symptoms:**
- Backup not created
- Backup file corrupted
- Insufficient disk space

**Solutions:**

1. **Check disk space:**
   ```bash
   df -h
   ```

2. **Verify backup path:**
   ```bash
   mkdir -p ./backups
   chmod 755 ./backups
   ```

3. **Check pg_dump availability:**
   ```bash
   which pg_dump
   ```

4. **Manual backup:**
   ```bash
   pg_dump -U odoo -d odoo13_db > backup.sql
   ```

#### Issue: "Cannot restore backup"

**Symptoms:**
- Restore fails
- Backup file corrupted
- Permission denied

**Solutions:**

1. **Verify backup file:**
   ```bash
   file backup.sql
   head -20 backup.sql
   ```

2. **Check permissions:**
   ```bash
   chmod 644 backup.sql
   ```

3. **Restore manually:**
   ```bash
   psql -U postgres -d odoo13_db < backup.sql
   ```

### Logging & Debugging

#### Issue: "Cannot find migration.log"

**Solutions:**
- Check current directory
- Verify write permissions
- Check log path in config

#### Issue: "Log file too large"

**Solutions:**
1. **Archive old logs:**
   ```bash
   gzip migration.log
   ```

2. **Clear logs:**
   ```bash
   > migration.log
   ```

3. **Configure log rotation:**
   - Use logrotate on Linux
   - Set up log archiving

### Getting Help

#### Debug Information to Collect

1. **Error message:**
   - Full error text
   - Stack trace
   - Error code

2. **Configuration:**
   - Database versions
   - Module list
   - Custom code details

3. **Logs:**
   - migration.log content
   - System logs
   - Database logs

4. **System info:**
   - OS version
   - Python version
   - PostgreSQL version

#### Support Resources

- Check migration.log for detailed errors
- Review MIGRATION_GUIDE.md for step-by-step help
- Check FEATURES.md for capability information
- Review code comments for implementation details

#### Reporting Issues

When reporting issues, include:
1. Error message and stack trace
2. Configuration details (sanitized)
3. Relevant log excerpts
4. Steps to reproduce
5. Expected vs. actual behavior
6. System information

## Prevention Tips

1. **Always test in non-production environment first**
2. **Create backups before migration**
3. **Document custom code and customizations**
4. **Review compatibility reports carefully**
5. **Plan adequate time for migration**
6. **Have rollback plan ready**
7. **Monitor migration progress**
8. **Verify data after migration**
9. **Test all critical workflows**
10. **Keep detailed migration logs**
