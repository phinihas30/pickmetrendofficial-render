# Fix migration history inconsistency

from django.db import migrations


def fix_migration_history(apps, schema_editor):
    """
    This migration fixes the inconsistent migration history by ensuring
    0003_create_token_tables is marked as applied if 0004_add_default_packages exists.
    """
    from django.db import connection

    with connection.cursor() as cursor:
        # Check if 0004 exists but 0003 doesn't
        cursor.execute("""
            SELECT COUNT(*) FROM django_migrations
            WHERE app = 'wallet' AND name = '0004_add_default_packages'
        """)
        has_0004 = cursor.fetchone()[0] > 0

        cursor.execute("""
            SELECT COUNT(*) FROM django_migrations
            WHERE app = 'wallet' AND name = '0003_create_token_tables'
        """)
        has_0003 = cursor.fetchone()[0] > 0

        if has_0004 and not has_0003:
            # Mark 0003 as applied with an earlier timestamp
            cursor.execute("""
                INSERT INTO django_migrations (app, name, applied)
                VALUES ('wallet', '0003_create_token_tables', NOW() - INTERVAL '1 hour')
                ON CONFLICT (app, name) DO NOTHING;
            """)
            print("✅ Fixed migration history: marked 0003_create_token_tables as applied")

        # Ensure token tables exist
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = 'wallet_tokenpackage'
            );
        """)

        if not cursor.fetchone()[0]:
            # Create TokenPackage table
            cursor.execute("""
                CREATE TABLE wallet_tokenpackage (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    name VARCHAR(100) NOT NULL,
                    tokens INTEGER NOT NULL CHECK (tokens >= 0),
                    price DECIMAL(10, 2) NOT NULL,
                    bonus_tokens INTEGER NOT NULL DEFAULT 0 CHECK (bonus_tokens >= 0),
                    description TEXT NOT NULL,
                    is_active BOOLEAN NOT NULL DEFAULT true,
                    is_popular BOOLEAN NOT NULL DEFAULT false,
                    sort_order INTEGER NOT NULL DEFAULT 0 CHECK (sort_order >= 0),
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
                );
            """)

            # Create indexes
            cursor.execute("CREATE INDEX wallet_tokenpackage_is_active_idx ON wallet_tokenpackage (is_active);")
            cursor.execute("CREATE INDEX wallet_tokenpackage_sort_order_idx ON wallet_tokenpackage (sort_order);")
            print("✅ Created TokenPackage table")

        # Check TokenPurchase table
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = 'wallet_tokenpurchase'
            );
        """)

        if not cursor.fetchone()[0]:
            # Create TokenPurchase table
            cursor.execute("""
                CREATE TABLE wallet_tokenpurchase (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    user_id INTEGER NOT NULL,
                    package_id UUID NOT NULL,
                    razorpay_order_id VARCHAR(100) NOT NULL UNIQUE,
                    razorpay_payment_id VARCHAR(100),
                    razorpay_signature VARCHAR(200),
                    amount_paid DECIMAL(10, 2) NOT NULL,
                    tokens_purchased INTEGER NOT NULL CHECK (tokens_purchased >= 0),
                    bonus_tokens INTEGER NOT NULL DEFAULT 0 CHECK (bonus_tokens >= 0),
                    payment_status VARCHAR(20) NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
                    completed_at TIMESTAMP WITH TIME ZONE,
                    wallet_transaction_id UUID
                );
            """)

            # Create foreign key constraints
            cursor.execute("""
                ALTER TABLE wallet_tokenpurchase
                ADD CONSTRAINT wallet_tokenpurchase_user_id_fkey
                FOREIGN KEY (user_id) REFERENCES auth_user (id) DEFERRABLE INITIALLY DEFERRED;
            """)

            cursor.execute("""
                ALTER TABLE wallet_tokenpurchase
                ADD CONSTRAINT wallet_tokenpurchase_package_id_fkey
                FOREIGN KEY (package_id) REFERENCES wallet_tokenpackage (id) DEFERRABLE INITIALLY DEFERRED;
            """)

            cursor.execute("""
                ALTER TABLE wallet_tokenpurchase
                ADD CONSTRAINT wallet_tokenpurchase_wallet_transaction_id_fkey
                FOREIGN KEY (wallet_transaction_id) REFERENCES wallet_wallettransaction (id) DEFERRABLE INITIALLY DEFERRED;
            """)

            # Create indexes
            cursor.execute("CREATE INDEX wallet_tokenpurchase_user_id_idx ON wallet_tokenpurchase (user_id);")
            cursor.execute("CREATE INDEX wallet_tokenpurchase_package_id_idx ON wallet_tokenpurchase (package_id);")
            cursor.execute("CREATE INDEX wallet_tokenpurchase_payment_status_idx ON wallet_tokenpurchase (payment_status);")
            cursor.execute("CREATE INDEX wallet_tokenpurchase_created_at_idx ON wallet_tokenpurchase (created_at);")
            print("✅ Created TokenPurchase table")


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
