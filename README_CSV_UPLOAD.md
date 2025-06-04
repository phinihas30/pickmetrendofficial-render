# CSV Product Upload Feature

This feature allows administrators to upload products in bulk using a CSV file.

## CSV Format

The CSV file should contain the following columns:

1. `name` (required) - The product name
2. `description` (optional) - Product description
3. `image` (optional) - URL to the product image
4. `price` (required) - Product price (decimal number)
5. `stock` (required) - Stock quantity (integer)

Example CSV content:
```
name,description,image,price,stock
T-Shirt,Comfortable cotton t-shirt,https://example.com/images/tshirt.jpg,19.99,100
Jeans,Blue denim jeans,https://example.com/images/jeans.jpg,39.99,50
Hoodie,Warm winter hoodie,https://example.com/images/hoodie.jpg,29.99,75
```

## Web Interface

1. Log in as an admin or staff user
2. Navigate to `/api/products/upload-csv/`
3. Select your CSV file and click "Upload CSV"
4. The system will process the file and display success/error messages
5. Products will be created or updated based on the CSV data

## Management Command

You can also upload products via the command line:

```
python manage.py upload_products_csv /path/to/products.csv
```

This will process the CSV file and output the results to the console.

## Notes

- If a product with the same name already exists, it will be updated rather than duplicated
- The slug is automatically generated from the product name
- Validation errors will be reported for each problematic row
- For web uploads, you must be logged in as staff/superuser 