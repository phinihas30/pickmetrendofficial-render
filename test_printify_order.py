import os
import sys
import django
import json

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from utils.printify import place_printify_order

def test_printify_order():
    """
    Test the Printify order placement functionality
    """
    # Sample customer details
    customer_details = {
        "first_name": "Test",
        "last_name": "Customer",
        "email": "test@example.com",
        "phone": "1234567890",
        "country": "US",
        "region": "CA",
        "address1": "123 Test Street",
        "address2": "Apt 4",
        "city": "Test City",
        "zip": "12345"
    }
    
    # Sample order details
    order_id = "TEST-ORDER-123"
    printify_product_id = "68164a56960c7decc0099a90"  # Replace with an actual Printify product ID
    variant_id = "63300"  # Replace with an actual variant ID
    
    # Place the test order
    print("Placing test order on Printify...")
    result = place_printify_order(
        order_id=order_id,
        customer_details=customer_details,
        printify_product_id=printify_product_id,
        variant_id=variant_id,
        quantity=1
    )
    
    # Print the result
    print("\nOrder placement result:")
    print(f"Success: {result['success']}")
    
    if result['success']:
        print(f"Printify Order ID: {result['printify_order_id']}")
        print(f"Status: {result['status']}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        if 'status_code' in result:
            print(f"Status Code: {result['status_code']}")
    
    # Print the full response data
    print("\nFull response data:")
    print(json.dumps(result['data'], indent=2))

if __name__ == "__main__":
    test_printify_order()
