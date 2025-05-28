#!/usr/bin/env python
"""
Check and fix Razorpay mode to ensure live keys are being used
"""
import os
import sys
import django
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from razorpay_settings.models import RazorpaySettings
from razorpay_settings.utils import get_razorpay_keys, get_razorpay_mode

def check_current_status():
    """Check current Razorpay configuration status"""
    print("🔍 CHECKING CURRENT RAZORPAY STATUS")
    print("=" * 60)
    
    try:
        # Check RazorpaySettings model
        razorpay_settings = RazorpaySettings.objects.first()
        
        if not razorpay_settings:
            print("❌ No RazorpaySettings found in database")
            return False
        
        print(f"✅ RazorpaySettings found (ID: {razorpay_settings.id})")
        print(f"   Test Key ID: {razorpay_settings.test_key_id}")
        print(f"   Live Key ID: {razorpay_settings.live_key_id}")
        print(f"   Is Live Mode: {razorpay_settings.is_live}")
        print(f"   Current Mode: {get_razorpay_mode()}")
        
        # Get active keys
        key_id, key_secret = get_razorpay_keys()
        print(f"   Active Key ID: {key_id}")
        print(f"   Active Key Secret: {'*' * len(key_secret)}")
        
        # Check if live keys are configured
        if not razorpay_settings.live_key_id or not razorpay_settings.live_key_secret:
            print("❌ Live keys are not configured")
            return False
        
        # Check current mode
        if razorpay_settings.is_live:
            print("✅ Currently in LIVE mode")
            if key_id.startswith('rzp_live_'):
                print("✅ Active key is LIVE key")
                return True
            else:
                print("❌ Active key is not LIVE key")
                return False
        else:
            print("⚠️ Currently in TEST mode")
            print("   Need to switch to LIVE mode for production")
            return False
            
    except Exception as e:
        print(f"❌ Error checking status: {str(e)}")
        return False

def switch_to_live_mode():
    """Switch RazorpaySettings to live mode"""
    print(f"\n🔄 SWITCHING TO LIVE MODE")
    print("=" * 60)
    
    try:
        razorpay_settings = RazorpaySettings.objects.first()
        
        if not razorpay_settings:
            print("❌ No RazorpaySettings found")
            return False
        
        # Check if live keys are configured
        if not razorpay_settings.live_key_id or not razorpay_settings.live_key_secret:
            print("❌ Live keys are not configured. Cannot switch to live mode.")
            print("   Live Key ID:", razorpay_settings.live_key_id or "Not set")
            print("   Live Key Secret:", "Set" if razorpay_settings.live_key_secret else "Not set")
            return False
        
        # Switch to live mode
        razorpay_settings.is_live = True
        razorpay_settings.save()
        
        print("✅ Successfully switched to LIVE mode")
        
        # Verify the switch
        key_id, key_secret = get_razorpay_keys()
        print(f"   New Active Key ID: {key_id}")
        print(f"   New Active Key Secret: {'*' * len(key_secret)}")
        
        if key_id.startswith('rzp_live_'):
            print("✅ Confirmed: Now using LIVE keys")
            return True
        else:
            print("❌ Error: Still using TEST keys")
            return False
            
    except Exception as e:
        print(f"❌ Error switching to live mode: {str(e)}")
        return False

def test_checkout_api():
    """Test the checkout API to see what key it returns"""
    print(f"\n🧪 TESTING CHECKOUT API")
    print("=" * 60)
    
    try:
        # Import here to avoid circular imports
        from orders.views import get_razorpay_keys as views_get_keys
        
        # Test the function used in views
        key_id, key_secret = views_get_keys()
        print(f"✅ Checkout API will use:")
        print(f"   Key ID: {key_id}")
        print(f"   Key Secret: {'*' * len(key_secret)}")
        
        if key_id.startswith('rzp_live_'):
            print("✅ Checkout will use LIVE keys")
            return True
        else:
            print("❌ Checkout will use TEST keys")
            return False
            
    except Exception as e:
        print(f"❌ Error testing checkout API: {str(e)}")
        return False

def verify_final_status():
    """Verify final status after changes"""
    print(f"\n✅ FINAL VERIFICATION")
    print("=" * 60)
    
    try:
        # Check settings
        razorpay_settings = RazorpaySettings.objects.first()
        key_id, key_secret = get_razorpay_keys()
        mode = get_razorpay_mode()
        
        print(f"Database Mode: {'Live' if razorpay_settings.is_live else 'Test'}")
        print(f"Utility Function Mode: {mode}")
        print(f"Active Key ID: {key_id}")
        print(f"Key Type: {'LIVE' if key_id.startswith('rzp_live_') else 'TEST'}")
        
        # Final status
        is_live_ready = (
            razorpay_settings.is_live and 
            key_id.startswith('rzp_live_') and 
            mode == 'Live'
        )
        
        if is_live_ready:
            print(f"\n🎉 SUCCESS: System is configured for LIVE payments!")
            print("✅ Database is in live mode")
            print("✅ Active keys are live keys")
            print("✅ Checkout API will use live keys")
            print("✅ Frontend will show 'Live Mode'")
        else:
            print(f"\n❌ ISSUE: System is not ready for live payments")
            print("   Check the status above for issues")
        
        return is_live_ready
        
    except Exception as e:
        print(f"❌ Error in final verification: {str(e)}")
        return False

def main():
    """Main function"""
    print("🚀 RAZORPAY LIVE MODE CONFIGURATION CHECK")
    print("=" * 60)
    
    # Step 1: Check current status
    current_ok = check_current_status()
    
    if current_ok:
        print(f"\n🎉 ALREADY CONFIGURED CORRECTLY!")
        print("✅ System is already using live keys")
        return
    
    # Step 2: Switch to live mode if needed
    print(f"\n🔧 FIXING CONFIGURATION...")
    switch_ok = switch_to_live_mode()
    
    if not switch_ok:
        print(f"\n❌ FAILED TO SWITCH TO LIVE MODE")
        print("Please check the error messages above")
        return
    
    # Step 3: Test checkout API
    checkout_ok = test_checkout_api()
    
    # Step 4: Final verification
    final_ok = verify_final_status()
    
    if final_ok:
        print(f"\n🎯 NEXT STEPS:")
        print("1. Test the checkout page")
        print("2. Verify 'Live Mode' is displayed")
        print("3. Test with small amounts")
        print("4. Monitor Razorpay dashboard")
    else:
        print(f"\n⚠️ MANUAL ACTION REQUIRED:")
        print("1. Go to Django Admin: /admin/")
        print("2. Navigate to: Razorpay Settings")
        print("3. Check 'Live Mode' checkbox")
        print("4. Save changes")

if __name__ == '__main__':
    main()
