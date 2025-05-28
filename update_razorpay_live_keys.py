#!/usr/bin/env python
"""
Update Razorpay live keys in the database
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

def update_razorpay_live_keys():
    """Update Razorpay live keys in the database"""
    print("🔑 UPDATING RAZORPAY LIVE KEYS")
    print("=" * 50)
    
    # Your live Razorpay keys
    live_key_id = "rzp_live_1IrGH0WEYdtFdh"
    live_key_secret = "y0CXtCz5Cdfet2PcH3tXetia"
    
    try:
        # Get or create RazorpaySettings instance
        razorpay_settings, created = RazorpaySettings.objects.get_or_create(
            defaults={
                'test_key_id': 'rzp_test_RFROlcqlSc1bpM',
                'test_key_secret': 'zLwVXZzKgDPsWn5W9fNskYDZ',
                'live_key_id': live_key_id,
                'live_key_secret': live_key_secret,
                'is_live': False  # Start with test mode for safety
            }
        )
        
        if created:
            print("✅ Created new RazorpaySettings instance")
        else:
            print("✅ Found existing RazorpaySettings instance")
            
        # Update live keys
        razorpay_settings.live_key_id = live_key_id
        razorpay_settings.live_key_secret = live_key_secret
        razorpay_settings.save()
        
        print(f"✅ Updated live keys:")
        print(f"   Live Key ID: {live_key_id}")
        print(f"   Live Key Secret: {'*' * len(live_key_secret)}")
        
        # Show current mode
        current_mode = "Live" if razorpay_settings.is_live else "Test"
        print(f"\n📊 Current Mode: {current_mode}")
        
        if razorpay_settings.is_live:
            print("⚠️  WARNING: Live mode is ACTIVE - Real payments will be processed!")
            print("💰 All transactions will be real money")
        else:
            print("✅ Test mode is active - Safe for testing")
            print("🧪 All transactions will be test payments")
        
        print(f"\n🔧 To switch to live mode:")
        print("1. Go to Django Admin: /admin/")
        print("2. Navigate to: Razorpay Settings > Razorpay Settings")
        print("3. Check the 'Live Mode' checkbox")
        print("4. Save the changes")
        
        print(f"\n⚠️  IMPORTANT REMINDERS:")
        print("- Test thoroughly before switching to live mode")
        print("- Monitor transactions in Razorpay dashboard")
        print("- Keep test mode for development")
        print("- Live mode should only be used in production")
        
        return razorpay_settings
        
    except Exception as e:
        print(f"❌ Error updating Razorpay keys: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def verify_keys():
    """Verify the keys are properly set"""
    print(f"\n🔍 VERIFYING RAZORPAY CONFIGURATION")
    print("=" * 50)
    
    try:
        razorpay_settings = RazorpaySettings.objects.first()
        
        if not razorpay_settings:
            print("❌ No RazorpaySettings found")
            return False
        
        print(f"✅ RazorpaySettings found (ID: {razorpay_settings.id})")
        print(f"   Test Key ID: {razorpay_settings.test_key_id}")
        print(f"   Live Key ID: {razorpay_settings.live_key_id}")
        print(f"   Current Mode: {'Live' if razorpay_settings.is_live else 'Test'}")
        
        # Test the get_keys method
        key_id, key_secret = razorpay_settings.get_keys()
        print(f"   Active Key ID: {key_id}")
        print(f"   Active Key Secret: {'*' * len(key_secret)}")
        
        # Verify live keys are set
        if razorpay_settings.live_key_id and razorpay_settings.live_key_secret:
            print("✅ Live keys are properly configured")
        else:
            print("❌ Live keys are missing")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error verifying keys: {str(e)}")
        return False

def show_admin_instructions():
    """Show instructions for admin configuration"""
    print(f"\n📋 ADMIN CONFIGURATION INSTRUCTIONS")
    print("=" * 50)
    
    print("1. **Access Django Admin:**")
    print("   - Local: http://localhost:8000/admin/")
    print("   - Production: https://your-backend-url.onrender.com/admin/")
    
    print("\n2. **Navigate to Razorpay Settings:**")
    print("   - Click on 'Razorpay Settings' in the admin panel")
    print("   - Click on the existing settings instance")
    
    print("\n3. **Configure Live Mode:**")
    print("   - ✅ Check 'Live Mode' checkbox for production")
    print("   - ❌ Uncheck 'Live Mode' checkbox for testing")
    print("   - Click 'Save'")
    
    print("\n4. **Verify Configuration:**")
    print("   - Check the 'Mode Display' field")
    print("   - Verify 'Current Key ID' shows correct key")
    
    print("\n5. **Frontend Configuration:**")
    print("   - Frontend will automatically use the correct key")
    print("   - No frontend changes needed")

def main():
    """Main function"""
    print("🚀 RAZORPAY LIVE KEYS UPDATE SCRIPT")
    print("=" * 50)
    
    # Update the keys
    razorpay_settings = update_razorpay_live_keys()
    
    if razorpay_settings:
        # Verify the configuration
        if verify_keys():
            print(f"\n🎉 SUCCESS!")
            print("✅ Razorpay live keys have been updated successfully")
            print("✅ Configuration verified")
            
            # Show admin instructions
            show_admin_instructions()
            
            print(f"\n🔄 NEXT STEPS:")
            print("1. Deploy to production (Render)")
            print("2. Set environment variables in Render dashboard")
            print("3. Switch to live mode in Django admin when ready")
            print("4. Test with small amounts first")
            print("5. Monitor Razorpay dashboard for transactions")
            
        else:
            print(f"\n❌ VERIFICATION FAILED")
            print("Please check the error messages above")
    else:
        print(f"\n❌ UPDATE FAILED")
        print("Please check the error messages above")

if __name__ == '__main__':
    main()
