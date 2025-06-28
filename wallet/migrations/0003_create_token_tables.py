# Create token tables using raw SQL to avoid conflicts

from django.db import migrations, connection
from django.conf import settings
import uuid


def create_token_tables(apps, schema_editor):
    """Create token tables using raw SQL"""
    with connection.cursor() as cursor:
        # Check if TokenPackage table exists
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

        # Check if TokenPurchase table exists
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


def reverse_token_tables(apps, schema_editor):
    """Drop token tables"""
    with connection.cursor() as cursor:
        cursor.execute("DROP TABLE IF EXISTS wallet_tokenpurchase CASCADE;")
        cursor.execute("DROP TABLE IF EXISTS wallet_tokenpackage CASCADE;")


class Migration(migrations.Migration):

    dependencies = [
        ('wallet', '0002_alter_wallettransaction_transaction_type_and_more'),
    ]

    operations = [
        migrations.RunPython(
            create_token_tables,
            reverse_token_tables,
        ),
    ]
