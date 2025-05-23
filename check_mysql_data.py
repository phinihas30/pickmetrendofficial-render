#!/usr/bin/env python
"""
Script to check MySQL database tables and their contents.
This script will:
1. Connect to the MySQL database
2. List all tables
3. Count records in key tables
4. Show sample data from important tables
"""
import os
import sys
import django
from django.db import connection
from django.conf import settings
from django.apps import apps

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

def get_table_counts():
    """Get record counts for all tables in the database"""
    with connection.cursor() as cursor:
        # Get all tables in the database
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        
        # Sort tables alphabetically
        tables.sort()
        
        # Get record count for each table
        table_counts = {}
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            table_counts[table] = count
        
        return table_counts

def get_sample_data(table_name, limit=5):
    """Get sample data from a table"""
    with connection.cursor() as cursor:
        # Check if table exists
        cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
        if not cursor.fetchone():
            return None
        
        # Get column names
        cursor.execute(f"DESCRIBE {table_name}")
        columns = [column[0] for column in cursor.fetchall()]
        
        # Get sample data
        cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
        rows = cursor.fetchall()
        
        return {
            'columns': columns,
            'rows': rows
        }

def check_database_connection():
    """Check if the database connection is working"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            print(f"Connected to MySQL version: {version}")
            
            # Get database name
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()[0]
            print(f"Database name: {db_name}")
            
            return True
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return False

def print_table_data(table_name, data):
    """Print table data in a formatted way"""
    if not data:
        print(f"Table '{table_name}' not found or empty")
        return
    
    columns = data['columns']
    rows = data['rows']
    
    # Print header
    print(f"\n=== {table_name} ===")
    print(" | ".join(columns))
    print("-" * (sum(len(col) for col in columns) + 3 * (len(columns) - 1)))
    
    # Print rows
    for row in rows:
        # Convert all values to strings and limit their length
        row_str = [str(val)[:50] + ('...' if len(str(val)) > 50 else '') for val in row]
        print(" | ".join(row_str))

def main():
    """Main function"""
    print("=" * 60)
    print("MYSQL DATABASE CHECK")
    print("=" * 60)
    
    # Check database connection
    if not check_database_connection():
        print("Failed to connect to the database. Please check your settings.")
        return
    
    # Get table counts
    print("\nChecking database tables...")
    table_counts = get_table_counts()
    
    # Print table counts
    print("\nTable record counts:")
    for table, count in table_counts.items():
        print(f"{table}: {count} records")
    
    # Check if we have data in key tables
    key_tables = [
        'auth_user',  # Django users
        'products_product',  # Products
        'orders_order',  # Orders
        'printify_printifyconfig',  # Printify configuration
        'razorpay_settings_razorpaysettings',  # Razorpay settings
        'site_settings_sitesettings'  # Site settings
    ]
    
    # Print sample data for key tables
    print("\nSample data from key tables:")
    for table in key_tables:
        if table in table_counts and table_counts[table] > 0:
            data = get_sample_data(table)
            print_table_data(table, data)
        else:
            print(f"\n=== {table} ===")
            print("No records found")
    
    print("\n" + "=" * 60)
    print("Database check completed")
    print("=" * 60)

if __name__ == "__main__":
    main()
