#!/usr/bin/env python
"""
Script to fix MySQL migration issues and set up the database properly.
This script will:
1. Test the MySQL connection
2. Create the database schema in MySQL
3. Dump data from SQLite
4. Import the data into MySQL

Usage:
    python fix_mysql_migration.py
"""
import os
import sys
import subprocess
import datetime
import shutil
import django
from django.conf import settings
from django.db import connections
from django.db.utils import OperationalError

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

def test_mysql_connection():
    """Test the MySQL database connection"""
    print("Testing MySQL connection...")
    try:
        # Get the database connection
        connection = connections['default']
        
        # Try to connect
        connection.ensure_connection()
        
        # Get database info
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            db_version = cursor.fetchone()[0]
            
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()[0]
        
        # Print connection info
        print("✅ MySQL connection successful!")
        print(f"Database name: {db_name}")
        print(f"MySQL version: {db_version}")
        
        # Print Django's database configuration
        db_settings = connection.settings_dict
        print("\nDjango Database Configuration:")
        print(f"ENGINE: {db_settings['ENGINE']}")
        print(f"NAME: {db_settings['NAME']}")
        print(f"USER: {db_settings['USER']}")
        print(f"HOST: {db_settings['HOST']}")
        print(f"PORT: {db_settings['PORT']}")
        
        return True
    except OperationalError as e:
        print(f"❌ MySQL connection failed: {e}")
        print("\nPossible solutions:")
        print("1. Make sure MySQL server is running")
        print("2. Check that the credentials in .env are correct")
        print("3. Run the setup_mysql_db.sql script as MySQL root user")
        return False
    except Exception as e:
        print(f"❌ An error occurred: {e}")
        return False

def setup_mysql_schema():
    """Create the MySQL database schema"""
    print("\nCreating MySQL database schema...")
    try:
        # Run Django migrations to create the schema
        subprocess.run(
            [sys.executable, 'manage.py', 'migrate'],
            check=True
        )
        print("✅ MySQL schema created successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating MySQL schema: {e}")
        return False

def backup_sqlite_db():
    """Create a backup of the SQLite database"""
    print("\nBacking up SQLite database...")
    sqlite_db_path = os.path.join(settings.BASE_DIR, 'db.sqlite3')
    if not os.path.exists(sqlite_db_path):
        print("❌ SQLite database not found at:", sqlite_db_path)
        return False
    
    # Create backups directory if it doesn't exist
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    os.makedirs(backup_dir, exist_ok=True)
    
    # Create a timestamped backup file
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = os.path.join(backup_dir, f'db_sqlite3_backup_{timestamp}.sqlite3')
    
    # Copy the database file
    shutil.copy2(sqlite_db_path, backup_path)
    print(f"✅ SQLite database backed up to: {backup_path}")
    return True

def dump_sqlite_data():
    """Dump data from SQLite database"""
    print("\nDumping data from SQLite database...")
    
    # Temporarily set USE_SQLITE to True to force SQLite connection
    os.environ['USE_SQLITE'] = 'true'
    
    # Reload Django settings to use SQLite
    django.setup()
    
    dump_path = os.path.join(settings.BASE_DIR, 'sqlite_dump.json')
    
    # Use Django's dumpdata management command
    try:
        subprocess.run(
            [sys.executable, 'manage.py', 'dumpdata', '--exclude', 'contenttypes', '--exclude', 'auth.permission', 
             '--indent', '2', '--output', dump_path],
            check=True
        )
        print(f"✅ Data dumped to: {dump_path}")
        
        # Reset USE_SQLITE to use MySQL again
        os.environ['USE_SQLITE'] = 'false'
        django.setup()
        
        return dump_path
    except subprocess.CalledProcessError as e:
        print(f"❌ Error dumping data: {e}")
        
        # Reset USE_SQLITE to use MySQL again
        os.environ['USE_SQLITE'] = 'false'
        django.setup()
        
        return None

def import_data_to_mysql(dump_path):
    """Import data into MySQL database"""
    print("\nImporting data to MySQL database...")
    if not os.path.exists(dump_path):
        print(f"❌ Dump file not found: {dump_path}")
        return False
    
    # Use Django's loaddata management command
    try:
        subprocess.run(
            [sys.executable, 'manage.py', 'loaddata', dump_path],
            check=True
        )
        print("✅ Data imported to MySQL successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error importing data: {e}")
        return False

def main():
    """Main function to orchestrate the migration"""
    print("=" * 60)
    print("MYSQL MIGRATION FIX UTILITY")
    print("=" * 60)
    
    # Step 1: Test MySQL connection
    if not test_mysql_connection():
        print("\n❌ MySQL connection test failed. Please fix the connection issues first.")
        return
    
    # Step 2: Setup MySQL schema
    if not setup_mysql_schema():
        print("\n❌ Failed to create MySQL schema. Aborting.")
        return
    
    # Ask if user wants to migrate data from SQLite
    migrate_data = input("\nDo you want to migrate data from SQLite to MySQL? (y/n): ").lower().strip() == 'y'
    
    if migrate_data:
        # Step 3: Backup SQLite database
        if not backup_sqlite_db():
            print("\n❌ Failed to backup SQLite database. Aborting data migration.")
            return
        
        # Step 4: Dump data from SQLite
        dump_path = dump_sqlite_data()
        if not dump_path:
            print("\n❌ Failed to dump data from SQLite. Aborting data migration.")
            return
        
        # Step 5: Import data to MySQL
        if not import_data_to_mysql(dump_path):
            print("\n❌ Failed to import data to MySQL. Aborting data migration.")
            return
    
    print("\n" + "=" * 60)
    print("✅ MySQL setup completed successfully!")
    print("=" * 60)
    
    if migrate_data:
        print("\nData migration completed successfully!")
    
    print("\nNext steps:")
    print("1. Verify that the database is working correctly")
    print("2. Run 'python manage.py createsuperuser' if you need a new admin user")
    print("3. Start the development server with 'python manage.py runserver'")

if __name__ == "__main__":
    main()
