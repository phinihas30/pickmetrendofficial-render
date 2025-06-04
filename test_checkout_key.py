#!/usr/bin/env python
"""
Test that checkout page will use live Razorpay keys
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

from razorpay_settings.utils import get_razorpay_keys

def test_checkout_key():
    """Test what key the checkout will use"""
    print("🧪 TESTING CHECKOUT RAZORPAY KEY")
    print("=" * 50)
    
    # This is exactly what the checkout API does now
    key_id, key_secret = get_razorpay_keys()
    
    print(f"✅ Checkout API will return:")
    print(f"   Key ID: {key_id}")
    print(f"   Key Secret: {'*' * len(key_secret)}")
    
    if key_id.startswith('rzp_live_'):
        print(f"✅ SUCCESS: Checkout will use LIVE keys!")
        print(f"✅ Frontend will show 'Live Mode'")
        print(f"✅ Real payments will be processed")
        return True
    elif key_id.startswith('rzp_test_'):
        print(f"❌ ISSUE: Checkout is still using TEST keys")
        print(f"❌ Frontend will show 'Test Mode'")
        print(f"❌ Only test payments will be processed")
        return False
    else:
        print(f"❓ UNKNOWN: Key format not recognized")
        return False

def simulate_checkout_response():
    """Simulate what the checkout API response will look like"""
    print(f"\n📋 SIMULATED CHECKOUT API RESPONSE")
    print("=" * 50)
    
    # Get the key that will be used
    key_id, _ = get_razorpay_keys()
    
    # This is what the frontend will receive
    simulated_response = {
        "razorpay": {
            "order_id": "order_example123",
            "amount": 2500,  # ₹25.00
            "currency": "INR",
            "key_id": key_id
        }
    }
    
    print("Frontend will receive this data:")
    print(f"  razorpay.key_id: {simulated_response['razorpay']['key_id']}")
    
    # Frontend logic simulation
    is_live = simulated_response['razorpay']['key_id'].startswith('rzp_live_')
    mode_display = "Live Mode" if is_live else "Test Mode"
    
    print(f"\nFrontend will display: '{mode_display}'")
    
    if is_live:
        print("✅ Users will see: 'Live Mode - Real charges will be made'")
        print("✅ No test card credentials will be shown")
    else:
        print("❌ Users will see: 'Test Mode - No real charges'")
        print("❌ Test card credentials will be shown")
    
    return is_live

def main():
    """Main test function"""
    print("🔍 CHECKOUT RAZORPAY KEY VERIFICATION")
    print("=" * 50)
    
    # Test 1: Check what key checkout will use
    checkout_ok = test_checkout_key()
    
    # Test 2: Simulate the full response
    response_ok = simulate_checkout_response()
    
    # Final result
    print(f"\n🎯 FINAL RESULT")
    print("=" * 50)
    
    if checkout_ok and response_ok:
        print("🎉 SUCCESS: Checkout page will use LIVE Razorpay keys!")
        print("✅ Backend fix is working correctly")
        print("✅ Frontend will show 'Live Mode'")
        print("✅ Real payments will be processed")
        
        print(f"\n📋 WHAT USERS WILL SEE:")
        print("- Payment form with 'Live Mode' indicator")
        print("- Green banner: 'Live Mode - Real charges will be made'")
        print("- No test card credentials displayed")
        print("- Razorpay payment gateway with live keys")
        
    else:
        print("❌ ISSUE: Checkout page is still using test keys")
        print("❌ Need to check configuration")
        
        print(f"\n🔧 TROUBLESHOOTING:")
        print("1. Check RazorpaySettings in Django admin")
        print("2. Ensure 'Live Mode' is checked")
        print("3. Verify live keys are configured")
        print("4. Restart Django server")

if __name__ == '__main__':
    main()
