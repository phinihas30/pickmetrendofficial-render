#!/usr/bin/env python
"""
Comprehensive Database Image Analysis
Check if all database images are properly fetched from Printify
"""
import os
import sys
import django
import requests
from pathlib import Path
from urllib.parse import urlparse
import time

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from products.models import Product, ProductImage
from printify.models import PrintifyProduct

def analyze_image_sources():
    """Analyze all image sources in the database"""
    print("🔍 DATABASE IMAGE SOURCE ANALYSIS")
    print("=" * 60)
    
    # Get all images
    all_images = ProductImage.objects.all()
    total_images = all_images.count()
    
    print(f"Total ProductImage records: {total_images}")
    
    # Categorize images by source
    printify_images = 0
    other_images = 0
    empty_urls = 0
    
    printify_domains = [
        'images-api.printify.com',
        'printify.com',
        'api.printify.com'
    ]
    
    source_breakdown = {}
    
    for image in all_images:
        if not image.image_url:
            empty_urls += 1
            continue
            
        # Parse URL to get domain
        try:
            parsed_url = urlparse(image.image_url)
            domain = parsed_url.netloc.lower()
            
            # Count by domain
            if domain in source_breakdown:
                source_breakdown[domain] += 1
            else:
                source_breakdown[domain] = 1
            
            # Check if it's from Printify
            is_printify = any(printify_domain in domain for printify_domain in printify_domains)
            
            if is_printify:
                printify_images += 1
            else:
                other_images += 1
                
        except Exception as e:
            print(f"Error parsing URL: {image.image_url[:50]}... - {str(e)}")
            other_images += 1
    
    print(f"\n📊 IMAGE SOURCE BREAKDOWN:")
    print(f"  Printify images: {printify_images} ({printify_images/total_images*100:.1f}%)")
    print(f"  Other sources: {other_images} ({other_images/total_images*100:.1f}%)")
    print(f"  Empty URLs: {empty_urls} ({empty_urls/total_images*100:.1f}%)")
    
    print(f"\n🌐 DOMAIN BREAKDOWN:")
    for domain, count in sorted(source_breakdown.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_images) * 100
        print(f"  {domain}: {count} images ({percentage:.1f}%)")
    
    return printify_images, other_images, empty_urls, source_breakdown

def test_image_accessibility(sample_size=20):
    """Test accessibility of sample images"""
    print(f"\n🔗 TESTING IMAGE ACCESSIBILITY (Sample: {sample_size})")
    print("=" * 60)
    
    # Get sample images
    sample_images = ProductImage.objects.filter(image_url__isnull=False)[:sample_size]
    
    accessible_count = 0
    broken_count = 0
    timeout_count = 0
    
    results = []
    
    for i, image in enumerate(sample_images):
        print(f"Testing image {i+1}/{len(sample_images)}: {image.product.name[:30]}...")
        
        try:
            start_time = time.time()
            response = requests.head(image.image_url, timeout=10)
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                accessible_count += 1
                status = "✅ Accessible"
            else:
                broken_count += 1
                status = f"❌ Error {response.status_code}"
            
            results.append({
                'url': image.image_url,
                'status_code': response.status_code,
                'response_time': response_time,
                'accessible': response.status_code == 200
            })
            
            print(f"  {status} ({response_time:.2f}s)")
            
        except requests.exceptions.Timeout:
            timeout_count += 1
            print(f"  ⏰ Timeout")
            results.append({
                'url': image.image_url,
                'status_code': 'timeout',
                'response_time': 10.0,
                'accessible': False
            })
            
        except Exception as e:
            broken_count += 1
            print(f"  ❌ Error: {str(e)}")
            results.append({
                'url': image.image_url,
                'status_code': 'error',
                'response_time': 0,
                'accessible': False
            })
    
    print(f"\n📊 ACCESSIBILITY RESULTS:")
    print(f"  Accessible: {accessible_count}/{len(sample_images)} ({accessible_count/len(sample_images)*100:.1f}%)")
    print(f"  Broken: {broken_count}/{len(sample_images)} ({broken_count/len(sample_images)*100:.1f}%)")
    print(f"  Timeouts: {timeout_count}/{len(sample_images)} ({timeout_count/len(sample_images)*100:.1f}%)")
    
    return results

def analyze_product_image_distribution():
    """Analyze how images are distributed across products"""
    print(f"\n📦 PRODUCT IMAGE DISTRIBUTION")
    print("=" * 60)
    
    products = Product.objects.all()
    
    for product in products:
        image_count = product.images.count()
        printify_count = product.images.filter(image_url__icontains='printify').count()
        
        print(f"\n📦 {product.name[:50]}...")
        print(f"  Total images: {image_count}")
        print(f"  Printify images: {printify_count}")
        print(f"  Other sources: {image_count - printify_count}")
        
        if image_count > 0:
            # Show first few image URLs
            sample_images = product.images.all()[:3]
            for i, img in enumerate(sample_images):
                domain = urlparse(img.image_url).netloc if img.image_url else 'No URL'
                print(f"    Image {i+1}: {domain}")

def check_printify_sync_status():
    """Check if PrintifyProduct records are synced with Product images"""
    print(f"\n🔄 PRINTIFY SYNC STATUS")
    print("=" * 60)
    
    printify_products = PrintifyProduct.objects.count()
    regular_products = Product.objects.count()
    
    print(f"PrintifyProduct records: {printify_products}")
    print(f"Product records: {regular_products}")
    
    if printify_products > 0:
        print(f"\n📋 PRINTIFY PRODUCT DETAILS:")
        for pp in PrintifyProduct.objects.all():
            images_in_json = len(pp.images_json) if pp.images_json else 0
            print(f"  {pp.title[:40]}...")
            print(f"    Printify ID: {pp.printify_id}")
            print(f"    Images in JSON: {images_in_json}")
            
            # Check if there's a corresponding Product
            try:
                product = Product.objects.get(printify_id=pp.printify_id)
                db_images = product.images.count()
                print(f"    Product found: {db_images} images in database")
            except Product.DoesNotExist:
                print(f"    ❌ No corresponding Product found")

def generate_recommendations():
    """Generate recommendations based on analysis"""
    print(f"\n💡 RECOMMENDATIONS")
    print("=" * 60)
    
    # Get current stats
    total_images = ProductImage.objects.count()
    printify_images = ProductImage.objects.filter(image_url__icontains='printify').count()
    
    if printify_images == total_images:
        print("✅ EXCELLENT: All images are from Printify!")
        print("  Your database is perfectly synced with Printify.")
        
    elif printify_images > total_images * 0.9:
        print("✅ GOOD: Most images are from Printify")
        print(f"  {printify_images}/{total_images} images are from Printify")
        print("  Consider checking the non-Printify images")
        
    elif printify_images > total_images * 0.5:
        print("⚠️ MIXED: Some images are not from Printify")
        print(f"  {printify_images}/{total_images} images are from Printify")
        print("  Recommendation: Re-sync with Printify to ensure consistency")
        
    else:
        print("❌ ISSUE: Most images are not from Printify")
        print(f"  Only {printify_images}/{total_images} images are from Printify")
        print("  Recommendation: Run full Printify sync immediately")
    
    print(f"\n🔧 NEXT STEPS:")
    print("1. If images are not from Printify, run: python fix_all_product_images.py")
    print("2. To sync new products: python manage.py sync_printify_products --shop_id 22150635")
    print("3. To test image accessibility: Use the health check endpoint")
    print("4. Monitor with: /api/health/printify/")

def main():
    """Main analysis function"""
    print("🖼️ COMPREHENSIVE DATABASE IMAGE ANALYSIS")
    print("=" * 60)
    
    # Step 1: Analyze image sources
    printify_count, other_count, empty_count, domains = analyze_image_sources()
    
    # Step 2: Test image accessibility
    accessibility_results = test_image_accessibility(20)
    
    # Step 3: Analyze product distribution
    analyze_product_image_distribution()
    
    # Step 4: Check Printify sync status
    check_printify_sync_status()
    
    # Step 5: Generate recommendations
    generate_recommendations()
    
    # Summary
    total_images = ProductImage.objects.count()
    accessible_images = sum(1 for r in accessibility_results if r['accessible'])
    
    print(f"\n📊 FINAL SUMMARY")
    print("=" * 60)
    print(f"Total images in database: {total_images}")
    print(f"Images from Printify: {printify_count} ({printify_count/total_images*100:.1f}%)")
    print(f"Sample accessibility rate: {accessible_images}/{len(accessibility_results)} ({accessible_images/len(accessibility_results)*100:.1f}%)")
    
    if printify_count == total_images and accessible_images == len(accessibility_results):
        print(f"\n🎉 PERFECT! All images are from Printify and accessible!")
    elif printify_count == total_images:
        print(f"\n✅ GOOD! All images are from Printify (some accessibility issues)")
    else:
        print(f"\n⚠️ MIXED! Some images are not from Printify")

if __name__ == '__main__':
    main()
