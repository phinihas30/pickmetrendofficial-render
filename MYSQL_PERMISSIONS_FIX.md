# MySQL Permissions Fix

This guide will help you fix the MySQL permissions issue that's causing the "Access denied" error.

## The Problem

You're seeing an error like this:
```
Access denied for user 'pickmetrend_user'@'localhost' to database 'pickmetrend'
```

This happens because the MySQL user doesn't have the proper permissions to access the database.

## Solution

### Option 1: Run the Setup SQL Script (Recommended)

1. Open MySQL command line as root:
   ```bash
   mysql -u root -p
   ```

2. Copy and paste the contents of the `setup_mysql_db.sql` file, or run:
   ```sql
   source C:/Users/phinn/OneDrive/Desktop/Dropshippingfinal/dropshipping_backend/setup_mysql_db.sql
   ```

3. Exit MySQL:
   ```sql
   EXIT;
   ```

### Option 2: Run the Commands Manually

If you prefer to run the commands manually:

1. Open MySQL command line as root:
   ```bash
   mysql -u root -p
   ```

2. Create the database:
   ```sql
   CREATE DATABASE IF NOT EXISTS pickmetrend CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

3. Create the user with the correct password:
   ```sql
   DROP USER IF EXISTS 'pickmetrend_user'@'localhost';
   CREATE USER 'pickmetrend_user'@'localhost' IDENTIFIED BY '15sixteen';
   ```

4. Grant permissions:
   ```sql
   GRANT ALL PRIVILEGES ON pickmetrend.* TO 'pickmetrend_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

5. Verify the user and permissions:
   ```sql
   SELECT user, host FROM mysql.user WHERE user = 'pickmetrend_user';
   SHOW GRANTS FOR 'pickmetrend_user'@'localhost';
   ```

6. Exit MySQL:
   ```sql
   EXIT;
   ```

## Verify the Fix

After fixing the permissions, run the migration fix script:

```bash
cd dropshipping_backend
python fix_mysql_migration.py
```

This script will:
1. Test the MySQL connection
2. Create the database schema
3. Optionally migrate data from SQLite to MySQL

## Troubleshooting

### MySQL Service Not Running

If MySQL is not running:

1. On Windows:
   - Open Services (services.msc)
   - Find "MySQL" service
   - Right-click and select "Start"

2. On Linux:
   ```bash
   sudo service mysql start
   ```

3. On macOS:
   ```bash
   brew services start mysql
   ```

### Wrong Port

Your `.env` file shows MySQL port as 3307, but the default is 3306. Make sure:

1. Your MySQL server is actually running on port 3307
2. Or change the port in `.env` to match your MySQL server's port

### Password Issues

If you're still having issues, try:

1. Resetting the MySQL user password:
   ```sql
   ALTER USER 'pickmetrend_user'@'localhost' IDENTIFIED BY '15sixteen';
   FLUSH PRIVILEGES;
   ```

2. Or creating a new user with a different name:
   ```sql
   CREATE USER 'pickmetrend_admin'@'localhost' IDENTIFIED BY '15sixteen';
   GRANT ALL PRIVILEGES ON pickmetrend.* TO 'pickmetrend_admin'@'localhost';
   FLUSH PRIVILEGES;
   ```
   
   Then update your `.env` file with the new username.

## Need More Help?

If you're still having issues:

1. Check the MySQL error log:
   - Windows: `C:\ProgramData\MySQL\MySQL Server X.X\data\HOSTNAME.err`
   - Linux: `/var/log/mysql/error.log`
   - macOS: `/usr/local/var/mysql/HOSTNAME.err`

2. Try connecting to MySQL directly with your user:
   ```bash
   mysql -u pickmetrend_user -p -P 3307
   ```
   
   Enter your password when prompted. If this fails, the issue is with the MySQL user credentials.
