#!/usr/bin/env python
"""
Production Spin Wheel Database Checker
Run this on your production server to diagnose Spin Wheel issues
"""
import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

def quick_database_check():
    """Quick check of Spin Wheel database status"""
    print("🎡 PRODUCTION SPIN WHEEL CHECK")
    print("=" * 40)
    
    try:
        from gaming.models import SpinWheelReward, SpinWheelSettings, SpinWheelHistory
        
        # Check settings
        settings_count = SpinWheelSettings.objects.count()
        print(f"Settings records: {settings_count}")
        
        if settings_count == 0:
            print("❌ NO SETTINGS FOUND - This causes 500 errors!")
            print("🔧 FIX: Run 'python manage.py setup_spin_wheel'")
            return False
        
        settings = SpinWheelSettings.objects.first()
        print(f"✅ Settings found - Active: {settings.is_active}")
        
        # Check rewards
        rewards_count = SpinWheelReward.objects.count()
        active_rewards = SpinWheelReward.objects.filter(is_active=True).count()
        print(f"Rewards: {rewards_count} total, {active_rewards} active")
        
        if active_rewards == 0:
            print("❌ NO ACTIVE REWARDS - This causes 500 errors!")
            print("🔧 FIX: Run 'python manage.py setup_spin_wheel'")
            return False
        
        print("✅ Rewards found")
        
        # Test API function
        from gaming.spin_wheel_api import _check_database_setup
        db_ok, db_message = _check_database_setup()
        print(f"API Check: {'✅ PASS' if db_ok else '❌ FAIL'}")
        if not db_ok:
            print(f"Error: {db_message}")
        
        return db_ok
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def setup_spin_wheel_if_needed():
    """Set up Spin Wheel if data is missing"""
    try:
        from gaming.models import SpinWheelReward, SpinWheelSettings
        
        # Check if setup is needed
        settings_count = SpinWheelSettings.objects.count()
        rewards_count = SpinWheelReward.objects.filter(is_active=True).count()
        
        if settings_count == 0 or rewards_count == 0:
            print("\n🔧 SETTING UP SPIN WHEEL...")
            
            # Create settings if missing
            if settings_count == 0:
                settings = SpinWheelSettings.objects.create(
                    cooldown_hours=24,
                    wheel_segments=8,
                    animation_duration=3000,
                    min_token_reward=1,
                    max_token_reward=50,
                    scratch_card_probability=0.2,
                    is_active=True,
                    maintenance_mode=False,
                )
                print("✅ Created default settings")
            
            # Create rewards if missing
            if rewards_count == 0:
                default_rewards = [
                    {'name': '5 Tokens', 'reward_type': 'tokens', 'value': 5, 'probability': 0.25},
                    {'name': '10 Tokens', 'reward_type': 'tokens', 'value': 10, 'probability': 0.20},
                    {'name': '15 Tokens', 'reward_type': 'tokens', 'value': 15, 'probability': 0.15},
                    {'name': '25 Tokens', 'reward_type': 'tokens', 'value': 25, 'probability': 0.10},
                    {'name': 'Scratch Card', 'reward_type': 'scratch_card', 'value': 1, 'probability': 0.15},
                    {'name': '5% Discount', 'reward_type': 'discount', 'value': 5, 'probability': 0.08},
                    {'name': '10% Discount', 'reward_type': 'discount', 'value': 10, 'probability': 0.05},
                    {'name': '2 Tokens', 'reward_type': 'tokens', 'value': 2, 'probability': 0.02},
                ]
                
                for reward_data in default_rewards:
                    SpinWheelReward.objects.create(
                        name=reward_data['name'],
                        reward_type=reward_data['reward_type'],
                        value=reward_data['value'],
                        probability=reward_data['probability'],
                        is_active=True,
                        extra_data={}
                    )
                
                print(f"✅ Created {len(default_rewards)} rewards")
            
            return True
        
        return False
        
    except Exception as e:
        print(f"❌ Setup failed: {str(e)}")
        return False

def test_api_endpoint():
    """Test the actual API endpoint"""
    try:
        from gaming.spin_wheel_api import spin_wheel_status
        from django.contrib.auth.models import User
        from django.test import RequestFactory
        from rest_framework.test import force_authenticate
        
        print("\n🧪 TESTING API ENDPOINT...")
        
        # Create test request
        factory = RequestFactory()
        request = factory.get('/api/gaming/spin-wheel/status/')
        
        # Get or create test user
        user, created = User.objects.get_or_create(
            username='test_spin_user',
            defaults={'email': 'test@example.com'}
        )
        force_authenticate(request, user=user)
        
        # Test the API
        response = spin_wheel_status(request)
        
        print(f"Status Code: {response.status_code}")
        print(f"Success: {response.data.get('success', False)}")
        
        if response.data.get('success'):
            print("✅ API ENDPOINT WORKING!")
            print(f"Can spin: {response.data.get('can_spin')}")
            print(f"Available rewards: {len(response.data.get('available_rewards', []))}")
        else:
            print("❌ API ENDPOINT FAILED!")
            print(f"Error: {response.data.get('error')}")
        
        return response.data.get('success', False)
        
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function"""
    # Quick check
    db_ok = quick_database_check()
    
    # Setup if needed
    if not db_ok:
        print("\n🔧 ATTEMPTING AUTO-FIX...")
        setup_spin_wheel_if_needed()
        
        # Re-check
        print("\n🔄 RE-CHECKING...")
        db_ok = quick_database_check()
    
    # Test API
    if db_ok:
        api_ok = test_api_endpoint()
    else:
        api_ok = False
    
    # Final status
    print("\n" + "=" * 40)
    if db_ok and api_ok:
        print("🎉 SPIN WHEEL IS WORKING!")
        print("The 500 errors should be resolved.")
    else:
        print("⚠️ ISSUES REMAIN!")
        print("Check the errors above for details.")
        
        if not db_ok:
            print("\n🔧 MANUAL FIX NEEDED:")
            print("1. Run: python manage.py migrate")
            print("2. Run: python manage.py setup_spin_wheel")
        
    return db_ok and api_ok

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n💥 CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
