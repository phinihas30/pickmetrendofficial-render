-- Fix migration history inconsistency
-- This script fixes the issue where 0004_add_default_packages is applied before 0003_create_token_tables

-- Check current migration state
SELECT 'Current wallet migrations:' as info;
SELECT app, name, applied FROM django_migrations 
WHERE app = 'wallet' AND name LIKE '%token%' 
ORDER BY name;

-- Fix the inconsistency by marking 0003 as applied if 0004 exists but 0003 doesn't
INSERT INTO django_migrations (app, name, applied) 
SELECT 'wallet', '0003_create_token_tables', NOW() - INTERVAL '1 hour'
WHERE EXISTS (
    SELECT 1 FROM django_migrations 
    WHERE app = 'wallet' AND name = '0004_add_default_packages'
) 
AND NOT EXISTS (
    SELECT 1 FROM django_migrations 
    WHERE app = 'wallet' AND name = '0003_create_token_tables'
);

-- Create TokenPackage table if it doesn't exist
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

-- Create indexes for TokenPackage if they don't exist
CREATE INDEX IF NOT EXISTS wallet_tokenpackage_is_active_idx ON wallet_tokenpackage (is_active);
CREATE INDEX IF NOT EXISTS wallet_tokenpackage_sort_order_idx ON wallet_tokenpackage (sort_order);

-- Create TokenPurchase table if it doesn't exist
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

-- Add foreign key constraints if they don't exist
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.table_constraints 
        WHERE constraint_name = 'wallet_tokenpurchase_user_id_fkey'
    ) THEN
        ALTER TABLE wallet_tokenpurchase 
        ADD CONSTRAINT wallet_tokenpurchase_user_id_fkey 
        FOREIGN KEY (user_id) REFERENCES auth_user (id) DEFERRABLE INITIALLY DEFERRED;
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.table_constraints 
        WHERE constraint_name = 'wallet_tokenpurchase_package_id_fkey'
    ) THEN
        ALTER TABLE wallet_tokenpurchase 
        ADD CONSTRAINT wallet_tokenpurchase_package_id_fkey 
        FOREIGN KEY (package_id) REFERENCES wallet_tokenpackage (id) DEFERRABLE INITIALLY DEFERRED;
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.table_constraints 
        WHERE constraint_name = 'wallet_tokenpurchase_wallet_transaction_id_fkey'
    ) THEN
        ALTER TABLE wallet_tokenpurchase 
        ADD CONSTRAINT wallet_tokenpurchase_wallet_transaction_id_fkey 
        FOREIGN KEY (wallet_transaction_id) REFERENCES wallet_wallettransaction (id) DEFERRABLE INITIALLY DEFERRED;
    END IF;
END $$;

-- Create indexes for TokenPurchase if they don't exist
CREATE INDEX IF NOT EXISTS wallet_tokenpurchase_user_id_idx ON wallet_tokenpurchase (user_id);
CREATE INDEX IF NOT EXISTS wallet_tokenpurchase_package_id_idx ON wallet_tokenpurchase (package_id);
CREATE INDEX IF NOT EXISTS wallet_tokenpurchase_payment_status_idx ON wallet_tokenpurchase (payment_status);
CREATE INDEX IF NOT EXISTS wallet_tokenpurchase_created_at_idx ON wallet_tokenpurchase (created_at);

-- Add default token packages if none exist
INSERT INTO wallet_tokenpackage (id, name, tokens, price, bonus_tokens, description, is_active, is_popular, sort_order, created_at, updated_at)
SELECT 
    gen_random_uuid(),
    package_data.name,
    package_data.tokens,
    package_data.price::DECIMAL(10,2),
    package_data.bonus_tokens,
    package_data.description,
    package_data.is_active,
    package_data.is_popular,
    package_data.sort_order,
    NOW(),
    NOW()
FROM (
    VALUES 
        ('Starter Pack', 100, '50.00', 0, 'Perfect for trying out games and earning your first rewards!', true, false, 1),
        ('Popular Pack', 250, '100.00', 25, 'Most popular choice! Get 25 bonus tokens free.', true, true, 2),
        ('Value Pack', 500, '180.00', 75, 'Great value with 75 bonus tokens. Best for regular players!', true, false, 3),
        ('Mega Pack', 1000, '300.00', 200, 'Ultimate gaming package with 200 bonus tokens!', true, false, 4)
) AS package_data(name, tokens, price, bonus_tokens, description, is_active, is_popular, sort_order)
WHERE NOT EXISTS (SELECT 1 FROM wallet_tokenpackage WHERE name = package_data.name);

-- Show final migration state
SELECT 'Fixed wallet migrations:' as info;
SELECT app, name, applied FROM django_migrations 
WHERE app = 'wallet' AND name LIKE '%token%' 
ORDER BY name;

-- Show token packages
SELECT 'Token packages created:' as info;
SELECT name, tokens, bonus_tokens, price FROM wallet_tokenpackage ORDER BY sort_order;
