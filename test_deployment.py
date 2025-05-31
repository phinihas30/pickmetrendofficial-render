#!/usr/bin/env python3
"""
Quick deployment test script
Run this after deployment to verify everything works
"""

import os
import sys

def test_basic_imports():
    """Test that basic Django functionality works"""
    print("🔍 Testing basic Django imports...")
    
    try:
        import django
        print(f"✅ Django {django.get_version()} imported successfully")
        
        from django.conf import settings
        print("✅ Django settings imported")
        
        from rest_framework import status
        print("✅ Django REST Framework imported")
        
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_database_connection():
    """Test database connectivity"""
    print("\n🔍 Testing database connection...")
    
    try:
        # Setup Django if not already done
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
        import django
        django.setup()
        
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result[0] == 1:
                print("✅ Database connection successful")
                return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_returns_app():
    """Test returns app specifically"""
    print("\n🔍 Testing returns app...")
    
    try:
        from returns.models import ReturnRequest
        print("✅ Returns models imported")
        
        from returns.views import ReturnRequestViewSet
        print("✅ Returns views imported")
        
        return True
    except ImportError as e:
        print(f"❌ Returns app import failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Deployment Test Suite")
    print("=" * 40)
    
    tests = [
        test_basic_imports,
        test_database_connection,
        test_returns_app
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! Deployment is successful!")
        return 0
    else:
        print("⚠️ Some tests failed. Check the logs above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
