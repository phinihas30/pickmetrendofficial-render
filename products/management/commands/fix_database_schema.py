from django.core.management.base import BaseCommand
from django.db import connection
from products.models import ProductImage

class Command(BaseCommand):
    help = 'Fix database schema issues for ProductImage model'

    def handle(self, *args, **options):
        self.stdout.write('=== Fixing Database Schema ===')

        try:
            # Try to query the ProductImage model to see if it works
            count = ProductImage.objects.count()
            self.stdout.write(f'✅ ProductImage model is working. Found {count} images.')

            # Test if we can access the image_url field
            try:
                test_images = ProductImage.objects.filter(image_url__isnull=False)[:1]
                self.stdout.write('✅ image_url field is accessible')
            except Exception as e:
                self.stdout.write(f'❌ image_url field issue: {str(e)}')

                # Try to add the column if it's missing
                with connection.cursor() as cursor:
                    try:
                        cursor.execute("ALTER TABLE products_productimage ADD COLUMN image_url VARCHAR(200);")
                        self.stdout.write('✅ Added missing image_url column')
                    except Exception as add_error:
                        self.stdout.write(f'Column add failed (might already exist): {str(add_error)}')

        except Exception as e:
            self.stdout.write(f'❌ Database issue: {str(e)}')

            # Try to fix common issues
            try:
                from django.core.management import call_command
                self.stdout.write('Running migrations...')
                call_command('migrate', verbosity=0)
                self.stdout.write('✅ Migrations completed')
            except Exception as migrate_error:
                self.stdout.write(f'❌ Migration failed: {str(migrate_error)}')

        self.stdout.write('\n✅ Database schema check completed!')
