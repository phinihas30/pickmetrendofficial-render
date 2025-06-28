#!/usr/bin/env python
"""
Direct database fix for migration history inconsistency
This script runs before Django migrations to fix the inconsistent state
"""

import os
import sys
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.db import connection

def fix_migration_state():
    """Fix migration history and create tables directly"""
    print("🔧 Fixing migration state directly in database...")
    
    with connection.cursor() as cursor:
        try:
            # Check current migration state
            print("📊 Checking current migration state...")
            cursor.execute("""
                SELECT app, name FROM django_migrations 
                WHERE app = 'wallet' AND name LIKE '%token%' 
                ORDER BY name;
            """)
            
            current_migrations = cursor.fetchall()
            print(f"Current token migrations: {current_migrations}")
            
            # Check specific migrations
            cursor.execute("""
                SELECT COUNT(*) FROM django_migrations 
                WHERE app = 'wallet' AND name = '0003_create_token_tables'
            """)
            has_0003 = cursor.fetchone()[0] > 0
            
            cursor.execute("""
                SELECT COUNT(*) FROM django_migrations 
                WHERE app = 'wallet' AND name = '0004_add_default_packages'
            """)
            has_0004 = cursor.fetchone()[0] > 0
            
            print(f"Has 0003: {has_0003}, Has 0004: {has_0004}")
            
            # Fix inconsistency
            if has_0004 and not has_0003:
                print("🚨 INCONSISTENCY DETECTED: Fixing migration history...")
                cursor.execute("""
                    INSERT INTO django_migrations (app, name, applied) 
                    VALUES ('wallet', '0003_create_token_tables', NOW() - INTERVAL '1 hour');
                """)
                print("✅ Marked 0003_create_token_tables as applied")
            
            # Ensure TokenPackage table exists
            print("🔧 Ensuring TokenPackage table exists...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS wallet_tokenpackage (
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
            cursor.execute("CREATE INDEX IF NOT EXISTS wallet_tokenpackage_is_active_idx ON wallet_tokenpackage (is_active);")
            cursor.execute("CREATE INDEX IF NOT EXISTS wallet_tokenpackage_sort_order_idx ON wallet_tokenpackage (sort_order);")
            print("✅ TokenPackage table ready")
            
            # Ensure TokenPurchase table exists
            print("🔧 Ensuring TokenPurchase table exists...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS wallet_tokenpurchase (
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
            
            # Add foreign key constraints (with error handling)
            try:
                cursor.execute("""
                    ALTER TABLE wallet_tokenpurchase 
                    ADD CONSTRAINT wallet_tokenpurchase_user_id_fkey 
                    FOREIGN KEY (user_id) REFERENCES auth_user (id) DEFERRABLE INITIALLY DEFERRED;
                """)
            except:
                pass  # Constraint might already exist
            
            try:
                cursor.execute("""
                    ALTER TABLE wallet_tokenpurchase 
                    ADD CONSTRAINT wallet_tokenpurchase_package_id_fkey 
                    FOREIGN KEY (package_id) REFERENCES wallet_tokenpackage (id) DEFERRABLE INITIALLY DEFERRED;
                """)
            except:
                pass  # Constraint might already exist
            
            try:
                cursor.execute("""
                    ALTER TABLE wallet_tokenpurchase 
                    ADD CONSTRAINT wallet_tokenpurchase_wallet_transaction_id_fkey 
                    FOREIGN KEY (wallet_transaction_id) REFERENCES wallet_wallettransaction (id) DEFERRABLE INITIALLY DEFERRED;
                """)
            except:
                pass  # Constraint might already exist
            
            # Create indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS wallet_tokenpurchase_user_id_idx ON wallet_tokenpurchase (user_id);")
            cursor.execute("CREATE INDEX IF NOT EXISTS wallet_tokenpurchase_package_id_idx ON wallet_tokenpurchase (package_id);")
            cursor.execute("CREATE INDEX IF NOT EXISTS wallet_tokenpurchase_payment_status_idx ON wallet_tokenpurchase (payment_status);")
            cursor.execute("CREATE INDEX IF NOT EXISTS wallet_tokenpurchase_created_at_idx ON wallet_tokenpurchase (created_at);")
            print("✅ TokenPurchase table ready")
            
            # Add default packages if none exist
            cursor.execute("SELECT COUNT(*) FROM wallet_tokenpackage;")
            package_count = cursor.fetchone()[0]
            
            if package_count == 0:
                print("📦 Adding default token packages...")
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
                
                print("✅ Default token packages added")
            else:
                print(f"ℹ️  {package_count} token packages already exist")
            
            print("🚀 Database state fixed successfully!")
            
        except Exception as e:
            print(f"❌ Error fixing database state: {e}")
            sys.exit(1)

if __name__ == '__main__':
    fix_migration_state()
