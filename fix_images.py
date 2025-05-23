import os
import django
import re
import requests
from urllib.parse import urlparse
from django.core.files.base import ContentFile

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from products.models import ProductImage

def fix_product_images():
    """
    Fix product images with URL paths
    """
    print("Starting to fix product images...")
    
    # Get all product images
    images = ProductImage.objects.all()
    fixed_count = 0
    
    for img in images:
        # Check if the image path looks like a URL
        if hasattr(img.image, 'name') and img.image.name and ('http://' in img.image.name or 'https://' in img.image.name):
            print(f"Found problematic image: {img.image.name}")
            
            # Extract the URL
            url_match = re.search(r'(https?://[^\s]+)', img.image.name)
            if url_match:
                url = url_match.group(1)
                print(f"Extracted URL: {url}")
                
                # Download the image
                try:
                    response = requests.get(url, stream=True)
                    if response.status_code == 200:
                        # Get the filename from the URL
                        parsed_url = urlparse(url)
                        filename = os.path.basename(parsed_url.path)
                        if not filename or '.' not in filename:
                            filename = f"image_{img.id}.jpg"
                        
                        # Create a ContentFile from the response content
                        content_file = ContentFile(response.content, name=filename)
                        
                        # Update the image field
                        img.image = content_file
                        img.save()
                        
                        print(f"Fixed image: {img.image.name}")
                        fixed_count += 1
                    else:
                        print(f"Failed to download image from {url}: HTTP {response.status_code}")
                except Exception as e:
                    print(f"Error downloading image from {url}: {str(e)}")
    
    print(f"Fixed {fixed_count} images.")

if __name__ == "__main__":
    fix_product_images()
