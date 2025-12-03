# Odoo Migration Tool - Installation & Setup

## System Requirements

### Minimum Requirements
- **Python:** 3.8 or higher
- **PostgreSQL:** 10 or higher
- **RAM:** 4 GB minimum (8 GB recommended)
- **Disk Space:** 20 GB minimum (depends on database size)
- **OS:** Linux, Windows, or macOS

### Recommended Requirements
- **Python:** 3.9 or higher
- **PostgreSQL:** 12 or higher
- **RAM:** 16 GB or more
- **Disk Space:** 50 GB or more
- **CPU:** Multi-core processor

## Prerequisites

### 1. Install Python

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install python3 python3-pip python3-venv
```

#### Linux (CentOS/RHEL)
```bash
sudo yum install python3 python3-pip
```

#### Windows
- Download from https://www.python.org/downloads/
- Run installer and check "Add Python to PATH"
- Verify installation:
  ```bash
  python --version
  ```

#### macOS
```bash
brew install python3
```

### 2. Install PostgreSQL

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### Linux (CentOS/RHEL)
```bash
sudo yum install postgresql-server postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### Windows
- Download from https://www.postgresql.org/download/windows/
- Run installer
- Remember the password for postgres user
- Verify installation:
  ```bash
  psql --version
  ```

#### macOS
```bash
brew install postgresql
brew services start postgresql
```

### 3. Install pg_dump

Usually comes with PostgreSQL, but verify:
```bash
which pg_dump
pg_dump --version
```

## Installation Steps

### Step 1: Clone/Download Migration Tool

```bash
# Create directory
mkdir -p ~/odoo-migration
cd ~/odoo-migration

# Copy migration tool files here
# Or clone from repository if available
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

### Step 4: Verify Installation

```bash
# Check Python packages
pip list

# Test imports
python3 -c "import psycopg2; import click; import yaml; print('All packages installed successfully!')"
```

## Configuration

### Step 1: Create Configuration File

#### Option A: Interactive Setup
```bash
python quick_start.py
# Follow the interactive wizard
```

#### Option B: Manual Configuration
```bash
# Copy sample config
cp config.yaml config.yaml.backup

# Edit with your details
nano config.yaml  # or use your preferred editor
```

### Step 2: Configure Database Connections

Edit `config.yaml`:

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

### Step 3: Configure Migration Options

```yaml
migration:
  backup_before_migration: true
  backup_path: ./backups
  log_path: ./logs
  dry_run: false
  parallel_workers: 4
  chunk_size: 1000

data_migration:
  migrate_users: true
  migrate_partners: true
  migrate_products: true
  migrate_sales: true
  migrate_purchases: true
  migrate_accounting: true
  migrate_inventory: true
  migrate_custom_data: true
```

## Database Setup

### Step 1: Create Odoo 13 Database (if not exists)

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE odoo13_db OWNER odoo ENCODING 'UTF8';

# Exit
\q
```

### Step 2: Create Odoo 18 Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE odoo18_db OWNER odoo ENCODING 'UTF8';

# Exit
\q
```

### Step 3: Verify Connections

```bash
# Test Odoo 13 connection
psql -h localhost -U odoo -d odoo13_db -c "SELECT version();"

# Test Odoo 18 connection
psql -h localhost -U odoo -d odoo18_db -c "SELECT version();"
```

## Verify Installation

### Test Database Connection

```bash
python3 << 'EOF'
from database_handler import DatabaseHandler

# Test source connection
source = DatabaseHandler('localhost', 5432, 'odoo13_db', 'odoo', 'password')
if source.connect():
    print("✓ Source database connection successful")
    source.disconnect()
else:
    print("✗ Source database connection failed")

# Test target connection
target = DatabaseHandler('localhost', 5432, 'odoo18_db', 'odoo', 'password')
if target.connect():
    print("✓ Target database connection successful")
    target.disconnect()
else:
    print("✗ Target database connection failed")
EOF
```

### Run Tests

```bash
# Run unit tests
python -m pytest test_migration.py -v

# Or use unittest
python -m unittest test_migration.py -v
```

## Troubleshooting Installation

### Issue: "ModuleNotFoundError: No module named 'psycopg2'"

**Solution:**
```bash
pip install psycopg2-binary
```

### Issue: "PostgreSQL not found"

**Solution:**
```bash
# Verify PostgreSQL is installed
which psql

# If not found, install PostgreSQL
# See Prerequisites section above
```

### Issue: "Permission denied" when accessing database

**Solution:**
```bash
# Check PostgreSQL user permissions
psql -U postgres -c "SELECT * FROM pg_user;"

# Grant permissions if needed
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE odoo13_db TO odoo;"
```

### Issue: "Python version too old"

**Solution:**
```bash
# Check Python version
python --version

# Install newer Python version
# See Prerequisites section above
```

## Running the Tool

### Quick Start

```bash
# Interactive setup and migration
python quick_start.py
```

### Full Migration

```bash
# Activate virtual environment first
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Run migration
python migration_tool.py migrate --config config.yaml --code-path /path/to/custom/modules
```

### Check Compatibility Only

```bash
python migration_tool.py check-compatibility --config config.yaml
```

### Scan Custom Code

```bash
python migration_tool.py scan-code --config config.yaml /path/to/custom/modules
```

## File Structure

```
odoo-migration/
├── requirements.txt              # Python dependencies
├── config.yaml                   # Configuration file
├── migration_tool.py             # Main migration tool
├── quick_start.py                # Interactive setup script
├── database_handler.py           # Database operations
├── module_compatibility.py       # Module compatibility checker
├── data_migrator.py              # Data migration logic
├── code_migrator.py              # Code analysis and migration
├── validation.py                 # Validation and verification
├── utils.py                      # Utility functions
├── test_migration.py             # Unit tests
├── README.md                     # Quick start guide
├── INSTALLATION.md               # This file
├── MIGRATION_GUIDE.md            # Step-by-step migration guide
├── FEATURES.md                   # Feature documentation
├── TROUBLESHOOTING.md            # Troubleshooting guide
├── backups/                      # Database backups (created during migration)
├── logs/                         # Migration logs (created during migration)
└── migration_report_*.txt        # Migration reports (created after migration)
```

## Environment Variables (Optional)

You can set environment variables instead of using config.yaml:

```bash
export ODOO_SOURCE_HOST=localhost
export ODOO_SOURCE_PORT=5432
export ODOO_SOURCE_DB=odoo13_db
export ODOO_SOURCE_USER=odoo
export ODOO_SOURCE_PASSWORD=password

export ODOO_TARGET_HOST=localhost
export ODOO_TARGET_PORT=5432
export ODOO_TARGET_DB=odoo18_db
export ODOO_TARGET_USER=odoo
export ODOO_TARGET_PASSWORD=password
```

## Docker Installation (Optional)

If you prefer to use Docker:

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install PostgreSQL client
RUN apt-get update && apt-get install -y postgresql-client

# Copy migration tool
COPY . .

# Install Python dependencies
RUN pip install -r requirements.txt

# Run migration tool
CMD ["python", "migration_tool.py", "migrate", "--config", "config.yaml"]
```

### Build and Run

```bash
# Build image
docker build -t odoo-migration .

# Run container
docker run -v $(pwd)/config.yaml:/app/config.yaml odoo-migration
```

## Next Steps

1. **Review Configuration:** Ensure config.yaml has correct database details
2. **Test Connections:** Run database connection tests
3. **Read Migration Guide:** Review MIGRATION_GUIDE.md
4. **Run Pre-Checks:** Execute module compatibility check
5. **Start Migration:** Run full migration process
6. **Validate Results:** Review migration reports

## Support

For issues or questions:
1. Check TROUBLESHOOTING.md
2. Review migration.log
3. Check FEATURES.md for capability information
4. Review code comments for implementation details

## Uninstallation

To remove the migration tool:

```bash
# Deactivate virtual environment
deactivate

# Remove directory
rm -rf ~/odoo-migration

# Or on Windows
rmdir /s odoo-migration
```

## Security Considerations

1. **Protect config.yaml:**
   ```bash
   chmod 600 config.yaml
   ```

2. **Use strong passwords:**
   - Change default PostgreSQL password
   - Use complex passwords for database users

3. **Secure backups:**
   ```bash
   chmod 700 ./backups
   ```

4. **Limit database access:**
   - Restrict PostgreSQL to localhost if possible
   - Use firewall rules
   - Implement VPN for remote access

5. **Audit logging:**
   - Review migration.log for suspicious activity
   - Keep backup of logs
   - Monitor database access

## Performance Tuning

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
   ```sql
   -- Increase shared_buffers in postgresql.conf
   shared_buffers = 256MB
   
   -- Increase work_mem
   work_mem = 16MB
   
   -- Increase maintenance_work_mem
   maintenance_work_mem = 256MB
   ```

4. **Disable unnecessary services:**
   - Stop other applications
   - Close unnecessary programs
   - Dedicate resources to migration

## Maintenance

### Regular Updates

```bash
# Update Python packages
pip install --upgrade -r requirements.txt

# Check for security updates
pip list --outdated
```

### Backup Management

```bash
# Archive old backups
tar -czf backups_archive.tar.gz backups/

# Clean up old backups (keep last 5)
ls -t backups/ | tail -n +6 | xargs rm
```

### Log Management

```bash
# Archive old logs
tar -czf logs_archive.tar.gz logs/

# Clean up old logs
find logs/ -name "*.log" -mtime +30 -delete
```
