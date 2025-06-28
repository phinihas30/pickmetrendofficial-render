# Data migration to add default token packages

from django.db import migrations, connection
from decimal import Decimal


def add_default_packages(apps, schema_editor):
    """Add default token packages using raw SQL to avoid model issues"""
    
    packages = [
        {
            'name': 'Starter Pack',
            'tokens': 100,
            'price': '50.00',
            'bonus_tokens': 0,
            'description': 'Perfect for trying out games and earning your first rewards!',
            'is_active': True,
            'is_popular': False,
            'sort_order': 1,
        },
        {
            'name': 'Popular Pack',
            'tokens': 250,
            'price': '100.00',
            'bonus_tokens': 25,
            'description': 'Most popular choice! Get 25 bonus tokens free.',
            'is_active': True,
            'is_popular': True,
            'sort_order': 2,
        },
        {
            'name': 'Value Pack',
            'tokens': 500,
            'price': '180.00',
            'bonus_tokens': 75,
            'description': 'Great value with 75 bonus tokens. Best for regular players!',
            'is_active': True,
            'is_popular': False,
            'sort_order': 3,
        },
        {
            'name': 'Mega Pack',
            'tokens': 1000,
            'price': '300.00',
            'bonus_tokens': 200,
            'description': 'Ultimate gaming package with 200 bonus tokens!',
            'is_active': True,
            'is_popular': False,
            'sort_order': 4,
        },
    ]
    
    with connection.cursor() as cursor:
        # Check if table exists first
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'wallet_tokenpackage'
            );
        """)
        
        if cursor.fetchone()[0]:  # Table exists
            for package in packages:
                # Check if package already exists
                cursor.execute(
                    "SELECT COUNT(*) FROM wallet_tokenpackage WHERE name = %s",
                    [package['name']]
                )
                
                if cursor.fetchone()[0] == 0:  # Package doesn't exist
                    cursor.execute("""
                        INSERT INTO wallet_tokenpackage 
                        (id, name, tokens, price, bonus_tokens, description, is_active, is_popular, sort_order, created_at, updated_at)
                        VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                    """, [
                        package['name'],
                        package['tokens'],
                        package['price'],
                        package['bonus_tokens'],
                        package['description'],
                        package['is_active'],
                        package['is_popular'],
                        package['sort_order']
                    ])


def remove_default_packages(apps, schema_editor):
    """Remove default token packages"""
    with connection.cursor() as cursor:
        # Check if table exists first
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'wallet_tokenpackage'
            );
        """)
        
        if cursor.fetchone()[0]:  # Table exists
            package_names = ['Starter Pack', 'Popular Pack', 'Value Pack', 'Mega Pack']
            for name in package_names:
                cursor.execute(
                    "DELETE FROM wallet_tokenpackage WHERE name = %s",
                    [name]
                )


class Migration(migrations.Migration):

    dependencies = [
        ('wallet', '0002_alter_wallettransaction_transaction_type_and_more'),
    ]

    operations = [
        migrations.RunPython(
            add_default_packages,
            remove_default_packages,
        ),
    ]
