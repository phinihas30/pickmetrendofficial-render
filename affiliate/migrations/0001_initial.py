# Clean migration to fix affiliate link length
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = []

    operations = [
        # Use a safe SQL command that won't fail if already applied
        migrations.RunSQL(
            sql="""
            DO $$
            BEGIN
                -- Check if the table exists and column needs to be altered
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'affiliate_affiliateproduct' 
                    AND column_name = 'affiliate_link' 
                    AND character_maximum_length = 200
                ) THEN
                    ALTER TABLE affiliate_affiliateproduct 
                    ALTER COLUMN affiliate_link TYPE VARCHAR(1000);
                END IF;
            END $$;
            """,
            reverse_sql="""
            DO $$
            BEGIN
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'affiliate_affiliateproduct' 
                    AND column_name = 'affiliate_link' 
                    AND character_maximum_length = 1000
                ) THEN
                    ALTER TABLE affiliate_affiliateproduct 
                    ALTER COLUMN affiliate_link TYPE VARCHAR(200);
                END IF;
            END $$;
            """
        ),
    ]
