# Simple initial migration
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = []

    operations = [
        # This migration does nothing - the fix_affiliate_field command handles everything
        migrations.RunSQL(
            sql="-- Migration handled by fix_affiliate_field management command",
            reverse_sql="-- No reverse needed"
        ),
    ]
