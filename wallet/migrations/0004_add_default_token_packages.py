# Data migration to add default token packages

from django.db import migrations
from decimal import Decimal


def create_default_token_packages(apps, schema_editor):
    """Create default token packages"""
    TokenPackage = apps.get_model('wallet', 'TokenPackage')
    
    # Default token packages
    packages = [
        {
            'name': 'Starter Pack',
            'tokens': 100,
            'price': Decimal('50.00'),
            'bonus_tokens': 0,
            'description': 'Perfect for trying out games and earning your first rewards!',
            'is_active': True,
            'is_popular': False,
            'sort_order': 1,
        },
        {
            'name': 'Popular Pack',
            'tokens': 250,
            'price': Decimal('100.00'),
            'bonus_tokens': 25,
            'description': 'Most popular choice! Get 25 bonus tokens free.',
            'is_active': True,
            'is_popular': True,
            'sort_order': 2,
        },
        {
            'name': 'Value Pack',
            'tokens': 500,
            'price': Decimal('180.00'),
            'bonus_tokens': 75,
            'description': 'Great value with 75 bonus tokens. Best for regular players!',
            'is_active': True,
            'is_popular': False,
            'sort_order': 3,
        },
        {
            'name': 'Mega Pack',
            'tokens': 1000,
            'price': Decimal('300.00'),
            'bonus_tokens': 200,
            'description': 'Ultimate gaming package with 200 bonus tokens!',
            'is_active': True,
            'is_popular': False,
            'sort_order': 4,
        },
    ]
    
    for package_data in packages:
        TokenPackage.objects.get_or_create(
            name=package_data['name'],
            defaults=package_data
        )


def remove_default_token_packages(apps, schema_editor):
    """Remove default token packages"""
    TokenPackage = apps.get_model('wallet', 'TokenPackage')
    
    package_names = ['Starter Pack', 'Popular Pack', 'Value Pack', 'Mega Pack']
    TokenPackage.objects.filter(name__in=package_names).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('wallet', '0003_tokenpackage_tokenpurchase'),
    ]

    operations = [
        migrations.RunPython(
            create_default_token_packages,
            remove_default_token_packages,
        ),
    ]
