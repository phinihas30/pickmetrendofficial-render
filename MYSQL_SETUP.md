# MySQL Database Setup for PickMeTrend

This guide provides instructions for setting up MySQL as the production database for the PickMeTrend dropshipping application.

## Prerequisites

- MySQL Server 8.0 or later installed
- Python 3.8 or later
- Django 5.0 or later
- mysqlclient Python package

## Installation

### 1. Install MySQL Server

#### On Ubuntu/Debian:
```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

#### On Windows:
- Download and install MySQL from the [official website](https://dev.mysql.com/downloads/installer/)
- Follow the installation wizard to set up MySQL

#### On macOS:
```bash
brew install mysql
brew services start mysql
mysql_secure_installation
```

### 2. Create Database and User

Log in to MySQL as root:

```bash
mysql -u root -p
```

Create the database and user:

```sql
CREATE DATABASE pickmetrend CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'pickmetrend_user'@'localhost' IDENTIFIED BY 'your_secure_password_here';
GRANT ALL PRIVILEGES ON pickmetrend.* TO 'pickmetrend_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. Install Required Python Packages

```bash
pip install mysqlclient
```

## Configuration

### 1. Update Environment Variables

Edit the `.env` file in the project root directory and update the MySQL connection parameters:

```
# Database settings - MySQL (Production)
MYSQL_DATABASE=pickmetrend
MYSQL_USER=pickmetrend_user
MYSQL_PASSWORD=15sixteen
MYSQL_HOST=localhost
MYSQL_PORT=3307
USE_SQLITE=false
```

### 2. Migrate Data from SQLite to MySQL (if needed)

If you have existing data in SQLite that you want to migrate to MySQL, run the migration script:

```bash
cd dropshipping_backend
python migrate_to_mysql.py
```

### 3. Apply Migrations

```bash
python manage.py migrate
```

### 4. Create Superuser (if needed)

```bash
python manage.py createsuperuser
```

## Troubleshooting

### Common Issues

#### Connection Refused
- Ensure MySQL server is running
- Check that the host and port are correct in your `.env` file
- Verify that the user has proper permissions

#### Authentication Error
- Verify the username and password in your `.env` file
- Ensure the user has been created with the correct privileges

#### Character Set Issues
- If you see strange characters in your data, ensure the database is using UTF-8 encoding
- You may need to convert existing data using the `ALTER TABLE` command

## Performance Optimization

For production environments, consider the following optimizations:

### 1. Connection Pooling

The Django settings already include connection pooling with `CONN_MAX_AGE = 600`. This keeps database connections open for 10 minutes.

### 2. MySQL Server Configuration

Edit your MySQL configuration file (`my.cnf` or `my.ini`) to optimize for your server's resources:

```ini
[mysqld]
# Increase buffer pool size (adjust based on available RAM)
innodb_buffer_pool_size = 1G

# Increase log file size
innodb_log_file_size = 256M

# Optimize for InnoDB
innodb_flush_log_at_trx_commit = 2
innodb_flush_method = O_DIRECT

# Query cache (for MySQL 5.7 and earlier)
query_cache_type = 1
query_cache_size = 64M
```

### 3. Regular Maintenance

Schedule regular maintenance tasks:

```sql
-- Analyze tables to update statistics
ANALYZE TABLE your_table_name;

-- Optimize tables to reclaim space
OPTIMIZE TABLE your_table_name;
```

## Backup Strategy

Implement a regular backup strategy:

```bash
# Create a backup script
mysqldump -u pickmetrend_user -p --databases pickmetrend > pickmetrend_backup_$(date +%Y%m%d).sql
```

Consider automating this with a cron job or scheduled task.
