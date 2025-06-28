"""
Management command to fix migration history inconsistency
"""

from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Fix migration history inconsistency for token tables'

    def handle(self, *args, **options):
        self.stdout.write('Fixing migration history...')
        
        with connection.cursor() as cursor:
            # Check current migration state
            cursor.execute("""
                SELECT app, name FROM django_migrations 
                WHERE app = 'wallet' AND name LIKE '%token%' 
                ORDER BY name;
            """)
            
            current_migrations = cursor.fetchall()
            self.stdout.write(f'Current token-related migrations: {current_migrations}')
            
            # Check if 0003_create_token_tables is missing but 0004_add_default_packages exists
            has_0003 = any('0003_create_token_tables' in migration[1] for migration in current_migrations)
            has_0004 = any('0004_add_default_packages' in migration[1] for migration in current_migrations)
            
            if has_0004 and not has_0003:
                self.stdout.write('Found inconsistency: 0004 exists but 0003 is missing')
                
                # Mark 0003_create_token_tables as applied
                cursor.execute("""
                    INSERT INTO django_migrations (app, name, applied) 
                    VALUES ('wallet', '0003_create_token_tables', NOW())
                    ON CONFLICT (app, name) DO NOTHING;
                """)
                
                self.stdout.write(self.style.SUCCESS('Marked 0003_create_token_tables as applied'))
            
            # Ensure tables exist
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'wallet_tokenpackage'
                );
            """)
            
            if not cursor.fetchone()[0]:
                self.stdout.write('TokenPackage table missing, creating...')
                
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
                
                self.stdout.write(self.style.SUCCESS('TokenPackage table created'))
            
            # Check TokenPurchase table
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'wallet_tokenpurchase'
                );
            """)
            
            if not cursor.fetchone()[0]:
                self.stdout.write('TokenPurchase table missing, creating...')
                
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
                
                self.stdout.write(self.style.SUCCESS('TokenPurchase table created'))
            
            # Add default packages if none exist
            cursor.execute("SELECT COUNT(*) FROM wallet_tokenpackage;")
            package_count = cursor.fetchone()[0]
            
            if package_count == 0:
                self.stdout.write('Adding default token packages...')
                
                packages = [
                    ('Starter Pack', 100, '50.00', 0, 'Perfect for trying out games and earning your first rewards!', True, False, 1),
                    ('Popular Pack', 250, '100.00', 25, 'Most popular choice! Get 25 bonus tokens free.', True, True, 2),
                    ('Value Pack', 500, '180.00', 75, 'Great value with 75 bonus tokens. Best for regular players!', True, False, 3),
                    ('Mega Pack', 1000, '300.00', 200, 'Ultimate gaming package with 200 bonus tokens!', True, False, 4),
                ]
                
                for name, tokens, price, bonus, desc, active, popular, order in packages:
                    cursor.execute("""
                        INSERT INTO wallet_tokenpackage 
                        (id, name, tokens, price, bonus_tokens, description, is_active, is_popular, sort_order, created_at, updated_at)
                        VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                    """, [name, tokens, price, bonus, desc, active, popular, order])
                
                self.stdout.write(self.style.SUCCESS('Default token packages added'))
        
        self.stdout.write(self.style.SUCCESS('Migration history fixed successfully!'))
