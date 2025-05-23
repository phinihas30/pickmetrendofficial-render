#!/usr/bin/env python
import os
import django
from django.db import connection

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

# Check database connection
with connection.cursor() as cursor:
    # Get database info
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()[0]
    print(f"MySQL version: {version}")
    
    cursor.execute("SELECT DATABASE()")
    db_name = cursor.fetchone()[0]
    print(f"Database name: {db_name}")
    
    # List all tables
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    print(f"\nFound {len(tables)} tables:")
    for table in tables:
        table_name = table[0]
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"- {table_name}: {count} records")
