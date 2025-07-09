# Migration to fix affiliate link length on existing table
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = []

    operations = [
        # Only alter the existing table, don't try to create anything
        migrations.RunSQL(
            sql="""
            -- Check if table exists and alter the column if needed
            DO $$
            BEGIN
                -- Only proceed if the table exists
                IF EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'affiliate_affiliateproduct') THEN
                    -- Check if column needs to be altered
                    IF EXISTS (
                        SELECT 1 FROM information_schema.columns 
                        WHERE table_name = 'affiliate_affiliateproduct' 
                        AND column_name = 'affiliate_link' 
                        AND (character_maximum_length IS NULL OR character_maximum_length < 1000)
                    ) THEN
                        -- Alter the column to 1000 characters
                        ALTER TABLE affiliate_affiliateproduct 
                        ALTER COLUMN affiliate_link TYPE VARCHAR(1000);
                        
                        RAISE NOTICE 'Successfully increased affiliate_link field to 1000 characters';
                    ELSE
                        RAISE NOTICE 'affiliate_link field is already 1000 characters or more';
                    END IF;
                ELSE
                    RAISE NOTICE 'Table affiliate_affiliateproduct does not exist, skipping migration';
                END IF;
            END $$;
            """,
            reverse_sql="""
            -- Reverse migration (reduce back to 200 characters)
            DO $$
            BEGIN
                IF EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'affiliate_affiliateproduct') THEN
                    ALTER TABLE affiliate_affiliateproduct 
                    ALTER COLUMN affiliate_link TYPE VARCHAR(200);
                END IF;
            END $$;
            """
        ),
    ]
