#!/usr/bin/env python3
"""
Test script to verify Cloudinary integration
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

def test_cloudinary_setup():
    """Test that Cloudinary is properly configured"""
    print("🔍 Testing Cloudinary Setup...")
    
    try:
        # Test 1: Import cloudinary modules
        import cloudinary
        import cloudinary.uploader
        import cloudinary.api
        print("✅ Cloudinary modules imported successfully")
        
        # Test 2: Check configuration
        from django.conf import settings
        cloudinary_config = getattr(settings, 'CLOUDINARY_STORAGE', {})
        
        if cloudinary_config:
            print(f"✅ Cloudinary configuration found:")
            print(f"   - Cloud Name: {cloudinary_config.get('CLOUD_NAME', 'Not set')}")
            print(f"   - API Key: {cloudinary_config.get('API_KEY', 'Not set')}")
            print(f"   - API Secret: {'*' * len(cloudinary_config.get('API_SECRET', '')) if cloudinary_config.get('API_SECRET') else 'Not set'}")
        else:
            print("❌ Cloudinary configuration not found")
            return False
        
        # Test 3: Check default file storage
        default_storage = getattr(settings, 'DEFAULT_FILE_STORAGE', '')
        if 'cloudinary' in default_storage.lower():
            print(f"✅ Default file storage set to Cloudinary: {default_storage}")
        else:
            print(f"⚠️ Default file storage not set to Cloudinary: {default_storage}")
        
        # Test 4: Test cloudinary configuration
        try:
            # This will test if the configuration is valid
            cloudinary.api.ping()
            print("✅ Cloudinary API connection successful")
        except Exception as e:
            print(f"❌ Cloudinary API connection failed: {e}")
            return False
        
        # Test 5: Import django-cloudinary-storage
        try:
            from cloudinary_storage.storage import MediaCloudinaryStorage
            print("✅ Django Cloudinary Storage imported successfully")
        except ImportError as e:
            print(f"❌ Django Cloudinary Storage import failed: {e}")
            return False
        
        # Test 6: Check if ProductImage model can use Cloudinary
        try:
            from products.models import ProductImage
            print("✅ ProductImage model imported successfully")
            
            # Check the upload_to path
            image_field = ProductImage._meta.get_field('image')
            print(f"✅ Image field upload_to: {image_field.upload_to}")
            
        except Exception as e:
            print(f"❌ ProductImage model test failed: {e}")
            return False
        
        print("\n🎉 Cloudinary Setup Test Summary:")
        print("✅ Modules: Working")
        print("✅ Configuration: Working") 
        print("✅ API Connection: Working")
        print("✅ Storage Backend: Working")
        print("✅ Model Integration: Working")
        print("\n🚀 Cloudinary is ready for image hosting!")
        
        return True
        
    except Exception as e:
        print(f"❌ Cloudinary setup test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_cloudinary_setup()
    sys.exit(0 if success else 1)
