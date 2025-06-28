"""
Management command to check and create token tables if needed
"""

from django.core.management.base import BaseCommand
from django.db import connection
from decimal import Decimal


class Command(BaseCommand):
    help = 'Check and create token tables if needed'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force-create',
            action='store_true',
            help='Force create tables even if they exist',
        )

    def handle(self, *args, **options):
        self.stdout.write('Checking token tables...')
        force_create = options['force_create']

        with connection.cursor() as cursor:
            # Check if TokenPackage table exists
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'wallet_tokenpackage'
                );
            """)
            
            tokenpackage_exists = cursor.fetchone()[0]
            self.stdout.write(f'TokenPackage table exists: {tokenpackage_exists}')
            
            # Check if TokenPurchase table exists
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'wallet_tokenpurchase'
                );
            """)
            
            tokenpurchase_exists = cursor.fetchone()[0]
            self.stdout.write(f'TokenPurchase table exists: {tokenpurchase_exists}')
            
            # Create TokenPackage table if it doesn't exist
            if not tokenpackage_exists:
                self.stdout.write('Creating TokenPackage table...')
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
                
                self.stdout.write(self.style.SUCCESS('TokenPackage table created successfully'))
            
            # Create TokenPurchase table if it doesn't exist
            if not tokenpurchase_exists:
                self.stdout.write('Creating TokenPurchase table...')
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
                
                self.stdout.write(self.style.SUCCESS('TokenPurchase table created successfully'))
            
            # Add default packages if TokenPackage table is empty
            if tokenpackage_exists or not tokenpackage_exists:  # Always check for packages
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
                    
                    self.stdout.write(self.style.SUCCESS('Default token packages added successfully'))
                else:
                    self.stdout.write(f'TokenPackage table already has {package_count} packages')
        
        self.stdout.write(self.style.SUCCESS('Token tables check completed!'))
