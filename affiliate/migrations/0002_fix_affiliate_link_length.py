# Migration to fix affiliate link field length
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('affiliate', '0001_initial'),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
            DO $$
            BEGIN
                -- Only alter if the column exists and is not already 1000 chars
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'affiliate_affiliateproduct' 
                    AND column_name = 'affiliate_link'
                ) AND EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'affiliate_affiliateproduct' 
                    AND column_name = 'affiliate_link' 
                    AND (character_maximum_length IS NULL OR character_maximum_length < 1000)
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
                ) THEN
                    ALTER TABLE affiliate_affiliateproduct 
                    ALTER COLUMN affiliate_link TYPE VARCHAR(200);
                END IF;
            END $$;
            """
        ),
    ]
