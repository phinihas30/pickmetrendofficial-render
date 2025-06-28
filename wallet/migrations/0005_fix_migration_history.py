# Fix migration history inconsistency

from django.db import migrations


def fix_migration_history(apps, schema_editor):
    """
    This migration fixes the inconsistent migration history.
    It doesn't perform any database operations, just marks the migration as applied.
    """
    pass


def reverse_fix(apps, schema_editor):
    """Reverse migration - does nothing"""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('wallet', '0003_create_token_tables'),
        ('wallet', '0004_add_default_packages'),
    ]

    operations = [
        migrations.RunPython(
            fix_migration_history,
            reverse_fix,
        ),
    ]
