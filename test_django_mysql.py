#!/usr/bin/env python
"""
Script to test Django's connection to MySQL.
This script will:
1. Load Django settings
2. Test the database connection
3. Show database configuration details
4. Run a simple query to verify read/write access
"""
import os
import sys
import django
from django.db import connections
from django.db.utils import OperationalError
from django.conf import settings

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

def test_database_connection():
    """Test the database connection"""
    try:
        # Get the database connection
        connection = connections['default']
        
        # Print database configuration
        db_settings = connection.settings_dict
        print("\nDjango Database Configuration:")
        print(f"ENGINE: {db_settings['ENGINE']}")
        print(f"NAME: {db_settings['NAME']}")
        print(f"USER: {db_settings['USER']}")
        print(f"HOST: {db_settings['HOST']}")
        print(f"PORT: {db_settings['PORT']}")
        
        # Try to connect
        connection.ensure_connection()
        
        # Get database info
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            db_version = cursor.fetchone()[0]
            
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()[0]
            
            cursor.execute("SHOW VARIABLES LIKE 'character_set_database'")
            charset = cursor.fetchone()[1]
            
            cursor.execute("SHOW VARIABLES LIKE 'collation_database'")
            collation = cursor.fetchone()[1]
        
        # Print connection info
        print("\n✅ Database connection successful!")
        print(f"Database engine: {connection.vendor}")
        print(f"Database name: {db_name}")
        print(f"Database version: {db_version}")
        print(f"Character set: {charset}")
        print(f"Collation: {collation}")
        
        # Test creating a temporary table
        print("\nTesting database write access...")
        with connection.cursor() as cursor:
            # Create a test table
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS django_test_table ("
                "id INT AUTO_INCREMENT PRIMARY KEY, "
                "test_column VARCHAR(255), "
                "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
            )
            
            # Insert a test record
            cursor.execute(
                "INSERT INTO django_test_table (test_column) VALUES (%s)",
                ["Test from Django " + django.__version__]
            )
            
            # Read the record back
            cursor.execute("SELECT * FROM django_test_table ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()
            print(f"✅ Successfully wrote and read from database: {result}")
            
            # Clean up
            cursor.execute("DROP TABLE django_test_table")
            print("✅ Test table cleaned up")
        
        return True
    except OperationalError as e:
        print(f"\n❌ Database connection failed: {e}")
        return False
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("DJANGO MYSQL CONNECTION TEST")
    print("=" * 60)
    
    # Check if USE_SQLITE is set
    use_sqlite = os.environ.get('USE_SQLITE', '').lower() == 'true'
    if use_sqlite:
        print("\n⚠️ Warning: USE_SQLITE is set to true in your environment.")
        print("This script will test SQLite instead of MySQL.")
        print("To test MySQL, set USE_SQLITE=false in your .env file.")
    
    # Test the connection
    success = test_database_connection()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Database connection test completed successfully!")
        print("=" * 60)
        
        # Check if we're using MySQL
        if 'mysql' in settings.DATABASES['default']['ENGINE']:
            print("\nYour Django application is successfully connected to MySQL!")
        else:
            print(f"\nYour Django application is connected to {settings.DATABASES['default']['ENGINE']}.")
            print("If you intended to use MySQL, check your settings.")
    else:
        print("\n" + "=" * 60)
        print("❌ Database connection test failed!")
        print("=" * 60)
