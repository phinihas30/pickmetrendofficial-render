import requests
import json
import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from printify.api_client import PrintifyAPIClient

def test_printify_api():
    """
    Test the Printify API integration
    """
    try:
        # Initialize the API client
        client = PrintifyAPIClient()
        
        # Get shops
        print("Getting shops...")
        shops = client.get_shops()
        print(f"Shops: {json.dumps(shops, indent=2)}")
        
        if shops:
            shop_id = shops[0]['id']
            
            # Get blueprints
            print("\nGetting blueprints...")
            blueprints = client.get_blueprints()
            print(f"Found {len(blueprints)} blueprints")
            
            if blueprints:
                blueprint = blueprints[0]
                blueprint_id = blueprint['id']
                
                # Get blueprint details
                print(f"\nGetting details for blueprint {blueprint_id}...")
                blueprint_details = client.get_blueprint(blueprint_id)
                print(f"Blueprint details: {json.dumps(blueprint_details, indent=2)}")
                
                # Get print providers
                print(f"\nGetting print providers for blueprint {blueprint_id}...")
                providers = client.get_blueprint_print_providers(blueprint_id)
                print(f"Found {len(providers)} print providers")
                
                if providers:
                    provider_id = providers[0]['id']
                    
                    # Get variants
                    print(f"\nGetting variants for blueprint {blueprint_id} and provider {provider_id}...")
                    variants = client.get_blueprint_variants(blueprint_id, provider_id)
                    print(f"Found {len(variants)} variants")
        
        print("\nPrintify API test completed successfully!")
        return True
    except Exception as e:
        print(f"Error testing Printify API: {str(e)}")
        return False

if __name__ == '__main__':
    test_printify_api()
