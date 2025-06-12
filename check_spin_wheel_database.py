#!/usr/bin/env python
"""
Production Database Checker for Spin Wheel
This script checks if all Spin Wheel components are properly set up in the database
"""
import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from gaming.models import SpinWheelReward, SpinWheelSettings, SpinWheelHistory
from django.contrib.auth.models import User
from django.db import connection

def check_database_connection():
    """Check if database connection is working"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
        print("✅ Database connection: OK")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        return False

def check_spin_wheel_tables():
    """Check if Spin Wheel tables exist and have data"""
    print("\n🔍 Checking Spin Wheel Tables...")
    
    try:
        # Check SpinWheelSettings
        settings_count = SpinWheelSettings.objects.count()
        print(f"📊 SpinWheelSettings records: {settings_count}")
        
        if settings_count > 0:
            settings = SpinWheelSettings.objects.first()
            print(f"   • Active: {settings.is_active}")
            print(f"   • Cooldown hours: {settings.cooldown_hours}")
            print(f"   • Wheel segments: {settings.wheel_segments}")
            print(f"   • Maintenance mode: {settings.maintenance_mode}")
        else:
            print("   ⚠️ No settings found - this will cause 500 errors!")
        
        # Check SpinWheelReward
        rewards_count = SpinWheelReward.objects.count()
        active_rewards_count = SpinWheelReward.objects.filter(is_active=True).count()
        print(f"📊 SpinWheelReward records: {rewards_count} (Active: {active_rewards_count})")
        
        if rewards_count > 0:
            print("   🎁 Available rewards:")
            for reward in SpinWheelReward.objects.filter(is_active=True)[:5]:
                print(f"      • {reward.name} ({reward.reward_type}) - {reward.probability*100:.1f}%")
            
            # Check probability sum
            total_prob = sum(r.probability for r in SpinWheelReward.objects.filter(is_active=True))
            print(f"   📈 Total probability: {total_prob:.3f}")
            if abs(total_prob - 1.0) > 0.01:
                print(f"   ⚠️ Warning: Probability should be close to 1.0")
        else:
            print("   ❌ No rewards found - this will cause 500 errors!")
        
        # Check SpinWheelHistory
        history_count = SpinWheelHistory.objects.count()
        print(f"📊 SpinWheelHistory records: {history_count}")
        
        if history_count > 0:
            recent_spins = SpinWheelHistory.objects.order_by('-spin_timestamp')[:3]
            print("   🕒 Recent spins:")
            for spin in recent_spins:
                print(f"      • {spin.user.username} - {spin.reward.name} at {spin.spin_timestamp}")
        
        return settings_count > 0 and rewards_count > 0
        
    except Exception as e:
        print(f"❌ Error checking tables: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def check_table_structure():
    """Check if tables have the correct structure"""
    print("\n🏗️ Checking Table Structure...")
    
    try:
        with connection.cursor() as cursor:
            # Check if tables exist
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name LIKE '%spin%'
                ORDER BY table_name;
            """)
            tables = cursor.fetchall()
            
            print("📋 Spin Wheel related tables:")
            for table in tables:
                print(f"   • {table[0]}")
            
            if not tables:
                print("   ❌ No Spin Wheel tables found!")
                return False
            
            return True
            
    except Exception as e:
        print(f"❌ Error checking table structure: {str(e)}")
        return False

def test_api_components():
    """Test if API components can be imported and work"""
    print("\n🧪 Testing API Components...")
    
    try:
        from gaming.spin_wheel_api import _check_database_setup, _select_random_reward
        
        # Test database setup check
        db_ok, db_message = _check_database_setup()
        print(f"📊 Database setup check: {'✅ PASS' if db_ok else '❌ FAIL'}")
        if not db_ok:
            print(f"   Error: {db_message}")
        
        # Test reward selection
        if db_ok:
            reward = _select_random_reward()
            if reward:
                print(f"🎁 Random reward selection: ✅ PASS ({reward.name})")
            else:
                print("🎁 Random reward selection: ❌ FAIL (No rewards returned)")
        
        return db_ok
        
    except Exception as e:
        print(f"❌ Error testing API components: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def check_migrations():
    """Check if migrations are applied"""
    print("\n🔄 Checking Migrations...")
    
    try:
        from django.db.migrations.executor import MigrationExecutor
        from django.db import connections
        
        executor = MigrationExecutor(connections['default'])
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        
        if plan:
            print("⚠️ Pending migrations found:")
            for migration, backwards in plan:
                print(f"   • {migration}")
            return False
        else:
            print("✅ All migrations applied")
            return True
            
    except Exception as e:
        print(f"❌ Error checking migrations: {str(e)}")
        return False

def main():
    """Main diagnostic function"""
    print("🎡 SPIN WHEEL DATABASE DIAGNOSTIC")
    print("=" * 50)
    
    # Check database connection
    if not check_database_connection():
        print("\n❌ Cannot proceed - database connection failed")
        return False
    
    # Check migrations
    migrations_ok = check_migrations()
    
    # Check table structure
    structure_ok = check_table_structure()
    
    # Check data
    data_ok = check_spin_wheel_tables()
    
    # Test API components
    api_ok = test_api_components()
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 DIAGNOSTIC SUMMARY")
    print("=" * 50)
    
    print(f"Database Connection: {'✅' if True else '❌'}")
    print(f"Migrations Applied: {'✅' if migrations_ok else '❌'}")
    print(f"Table Structure: {'✅' if structure_ok else '❌'}")
    print(f"Data Present: {'✅' if data_ok else '❌'}")
    print(f"API Components: {'✅' if api_ok else '❌'}")
    
    overall_status = all([migrations_ok, structure_ok, data_ok, api_ok])
    
    if overall_status:
        print("\n🎉 SPIN WHEEL IS READY!")
        print("The 500 errors should be resolved.")
    else:
        print("\n⚠️ ISSUES FOUND!")
        print("This explains the 500 errors in production.")
        
        print("\n🔧 RECOMMENDED ACTIONS:")
        if not migrations_ok:
            print("1. Run: python manage.py migrate")
        if not data_ok:
            print("2. Run: python manage.py setup_spin_wheel")
        print("3. Check server logs for specific errors")
    
    return overall_status

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n💥 CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
