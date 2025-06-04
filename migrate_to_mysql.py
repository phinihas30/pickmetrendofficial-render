#!/usr/bin/env python
"""
Script to migrate data from SQLite to MySQL database.

This script will:
1. Create a backup of the SQLite database
2. Dump the data from SQLite
3. Create the MySQL database schema
4. Import the data into MySQL

Usage:
    python migrate_to_mysql.py

Requirements:
    - Django
    - mysqlclient
    - sqlite3
"""
import os
import sys
import subprocess
import datetime
import shutil
import django
from django.conf import settings

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

def backup_sqlite_db():
    """Create a backup of the SQLite database"""
    sqlite_db_path = os.path.join(settings.BASE_DIR, 'db.sqlite3')
    if not os.path.exists(sqlite_db_path):
        print("SQLite database not found at:", sqlite_db_path)
        return False
    
    # Create backups directory if it doesn't exist
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    os.makedirs(backup_dir, exist_ok=True)
    
    # Create a timestamped backup file
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = os.path.join(backup_dir, f'db_sqlite3_backup_{timestamp}.sqlite3')
    
    # Copy the database file
    shutil.copy2(sqlite_db_path, backup_path)
    print(f"SQLite database backed up to: {backup_path}")
    return True

def dump_sqlite_data():
    """Dump data from SQLite database"""
    sqlite_db_path = os.path.join(settings.BASE_DIR, 'db.sqlite3')
    dump_path = os.path.join(settings.BASE_DIR, 'sqlite_dump.json')
    
    # Use Django's dumpdata management command
    try:
        subprocess.run(
            [sys.executable, 'manage.py', 'dumpdata', '--exclude', 'contenttypes', '--exclude', 'auth.permission', 
             '--indent', '2', '--output', dump_path],
            check=True
        )
        print(f"Data dumped to: {dump_path}")
        return dump_path
    except subprocess.CalledProcessError as e:
        print(f"Error dumping data: {e}")
        return None

def setup_mysql_schema():
    """Create the MySQL database schema"""
    # Temporarily set USE_SQLITE to False to force MySQL connection
    os.environ['USE_SQLITE'] = 'false'
    
    # Run Django migrations to create the schema
    try:
        subprocess.run(
            [sys.executable, 'manage.py', 'migrate'],
            check=True
        )
        print("MySQL schema created successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error creating MySQL schema: {e}")
        return False

def import_data_to_mysql(dump_path):
    """Import data into MySQL database"""
    if not os.path.exists(dump_path):
        print(f"Dump file not found: {dump_path}")
        return False
    
    # Use Django's loaddata management command
    try:
        subprocess.run(
            [sys.executable, 'manage.py', 'loaddata', dump_path],
            check=True
        )
        print("Data imported to MySQL successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error importing data: {e}")
        return False

def main():
    """Main function to orchestrate the migration"""
    print("Starting migration from SQLite to MySQL...")
    
    # Step 1: Backup SQLite database
    if not backup_sqlite_db():
        print("Failed to backup SQLite database. Aborting.")
        return
    
    # Step 2: Dump data from SQLite
    dump_path = dump_sqlite_data()
    if not dump_path:
        print("Failed to dump data from SQLite. Aborting.")
        return
    
    # Step 3: Setup MySQL schema
    if not setup_mysql_schema():
        print("Failed to create MySQL schema. Aborting.")
        return
    
    # Step 4: Import data to MySQL
    if not import_data_to_mysql(dump_path):
        print("Failed to import data to MySQL. Aborting.")
        return
    
    print("\nMigration completed successfully!")
    print("\nNext steps:")
    print("1. Verify that all data has been migrated correctly")
    print("2. Update your settings to use MySQL as the default database")
    print("3. Consider removing the SQLite database file if no longer needed")

if __name__ == "__main__":
    main()
