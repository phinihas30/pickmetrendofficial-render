# Migration to mark current database state as migrated
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = []

    operations = [
        # This is a no-op migration that just marks the current state
        # The database already has the tables, so we just need to record
        # that migrations have been applied
        migrations.RunSQL(
            sql="-- Database tables already exist, marking as migrated",
            reverse_sql="-- No reverse needed"
        ),
    ]
