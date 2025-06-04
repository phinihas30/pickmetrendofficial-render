import os
import sys
import django
import json

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from printify.api_client import PrintifyAPIClient
from printify.models import PrintifyProduct
from products.models import Product

def sync_printify_products():
    print("Starting Printify product sync...")

    # Initialize API client
    client = PrintifyAPIClient()

    # Get shops
    shops = client.get_shops()
    if not shops:
        print("No shops found")
        return

    shop_id = shops[0]['id']
    print(f"Using shop ID: {shop_id}")

    # Get products from Printify
    printify_products = client.get_products(shop_id)

    # Check if the response is a list or a dict with a 'data' key
    if isinstance(printify_products, dict) and 'data' in printify_products:
        printify_products = printify_products.get('data', [])

    print(f"Found {len(printify_products)} products in Printify")

    # Process each product
    for product_data in printify_products:
        if isinstance(product_data, str):
            print(f"Unexpected product data format: {product_data}")
            continue

        printify_id = str(product_data.get('id', ''))
        if not printify_id:
            print(f"Product missing ID: {product_data}")
            continue

        print(f"Processing product ID: {printify_id}")

        # Get detailed product information
        detailed_product = client.get_product(shop_id, printify_id)

        # Extract relevant data
        title = detailed_product.get('title', '')
        description = detailed_product.get('description', '')

        # Extract variants and images
        variants_json = detailed_product.get('variants', [])

        print(f"Product: {title}")
        print(f"Variants: {len(variants_json)}")

        # Get the blueprint ID and print provider ID
        blueprint_id = detailed_product.get('blueprint_id', '')
        print_provider_id = detailed_product.get('print_provider_id', '')

        # Get the blueprint details to find option names
        try:
            blueprint = client.get_blueprint(blueprint_id)
            if isinstance(blueprint, str):
                print(f"Error: Blueprint returned as string: {blueprint}")
                blueprint = {}
            print(f"Blueprint: {blueprint.get('title', '')}")

            # Get the options from the blueprint
            options_data = blueprint.get('options', [])
            option_names = {}
            for option in options_data:
                option_id = option.get('id')
                option_name = option.get('name', '').lower()
                option_names[option_id] = option_name
                print(f"Option {option_id}: {option_name}")

            # Process variants to extract size and color
            sizes = set()
            colors = set()

            # Get the print provider variants to map option values
            provider_variants = client.get_blueprint_variants(blueprint_id, print_provider_id)
            if isinstance(provider_variants, str):
                print(f"Error: Provider variants returned as string: {provider_variants}")
                provider_variants = []

            # Create a mapping of option values
            option_values = {}
            for variant in provider_variants:
                if not isinstance(variant, dict):
                    continue
                options = variant.get('options', {})
                for option_id, value_id in options.items():
                    if option_id not in option_values:
                        option_values[option_id] = {}
                    option_values[option_id][value_id] = variant.get('title', '')

            # Process the product variants
            processed_variants = []
            for variant in variants_json:
                variant_options = variant.get('options', [])
                variant_title = variant.get('title', '')

                # Create a new variant object with proper options
                new_variant = {
                    'id': variant.get('id'),
                    'title': variant_title,
                    'price': variant.get('price'),
                    'sku': variant.get('sku'),
                    'is_available': variant.get('is_available', True),
                    'options': {}
                }

                # Extract size and color from options
                for i, option_id in enumerate(variant_options):
                    option_name = option_names.get(str(i+1), f"option_{i+1}")
                    option_value = option_values.get(str(i+1), {}).get(str(option_id), f"value_{option_id}")

                    new_variant['options'][option_name] = option_value

                    if 'size' in option_name:
                        sizes.add(option_value)
                    elif 'color' in option_name:
                        colors.add(option_value)

                processed_variants.append(new_variant)

            # Replace the original variants with processed ones
            variants_json = processed_variants

            print(f"Processed variants: {len(variants_json)}")
            print(f"Available sizes: {sorted(list(sizes))}")
            print(f"Available colors: {sorted(list(colors))}")

        except Exception as e:
            print(f"Error processing blueprint options: {str(e)}")

        # Update PrintifyProduct
        try:
            printify_product, created = PrintifyProduct.objects.update_or_create(
                printify_id=printify_id,
                defaults={
                    'title': title,
                    'description': description,
                    'variants_json': variants_json
                }
            )

            if created:
                print(f"Created new PrintifyProduct: {title}")
            else:
                print(f"Updated existing PrintifyProduct: {title}")

            # Update corresponding Django product
            try:
                product = Product.objects.get(printify_id=printify_id)
                product.variants_json = variants_json
                product.save()
                print(f"Updated Django product with variants")
            except Product.DoesNotExist:
                print(f"No Django product found for Printify ID: {printify_id}")

        except Exception as e:
            print(f"Error processing product {printify_id}: {str(e)}")

    print("Printify product sync completed")

if __name__ == "__main__":
    sync_printify_products()
