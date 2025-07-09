# Merge migration to resolve conflicts
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('affiliate', '0001_fix_affiliate_link_length'),
        ('affiliate', '0002_increase_affiliate_link_length'),
    ]

    operations = [
        # This migration merges the conflicting migrations
        # The actual field change should already be applied by one of the previous migrations
        migrations.RunSQL(
            sql="""
            DO $$
            BEGIN
                -- Ensure the affiliate_link field is 1000 characters
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'affiliate_affiliateproduct' 
                    AND column_name = 'affiliate_link' 
                    AND character_maximum_length < 1000
                ) THEN
                    ALTER TABLE affiliate_affiliateproduct 
                    ALTER COLUMN affiliate_link TYPE VARCHAR(1000);
                END IF;
            END $$;
            """,
            reverse_sql="-- No reverse needed for merge migration"
        ),
    ]
