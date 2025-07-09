# Simple migration to increase affiliate_link field length
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = []

    operations = [
        migrations.RunSQL(
            "ALTER TABLE affiliate_affiliateproduct ALTER COLUMN affiliate_link TYPE VARCHAR(1000);",
            reverse_sql="ALTER TABLE affiliate_affiliateproduct ALTER COLUMN affiliate_link TYPE VARCHAR(200);"
        ),
    ]
