# No-op migration for token models (tables already exist)

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('wallet', '0002_alter_wallettransaction_transaction_type_and_more'),
    ]

    operations = [
        # No operations - this migration just marks that TokenPackage and TokenPurchase
        # models are now part of the migration history without trying to create tables
        # that may already exist
    ]
