#!/usr/bin/env python
"""
Script to test MySQL database connection.
"""
import os
import sys
import django
from django.db import connections
from django.db.utils import OperationalError

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

def test_database_connection():
    """Test the database connection"""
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
            
            cursor.execute("SHOW VARIABLES LIKE 'character_set_database'")
            charset = cursor.fetchone()[1]
            
            cursor.execute("SHOW VARIABLES LIKE 'collation_database'")
            collation = cursor.fetchone()[1]
        
        # Print connection info
        print("Database connection successful!")
        print(f"Database engine: {connection.vendor}")
        print(f"Database name: {db_name}")
        print(f"Database version: {db_version}")
        print(f"Character set: {charset}")
        print(f"Collation: {collation}")
        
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
        print(f"Database connection failed: {e}")
        return False
    except Exception as e:
        print(f"An error occurred: {e}")
        return False

if __name__ == "__main__":
    test_database_connection()
