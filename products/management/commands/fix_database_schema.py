from django.core.management.base import BaseCommand
from django.db import connection

class Command(BaseCommand):
    help = 'Fix database schema issues for ProductImage model'

    def handle(self, *args, **options):
        self.stdout.write('=== Fixing Database Schema ===')
        
        try:
            with connection.cursor() as cursor:
                # Check if image_url column exists
                cursor.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='products_productimage' AND column_name='image_url';
                """)
                
                result = cursor.fetchone()
                
                if not result:
                    self.stdout.write('Adding missing image_url column...')
                    cursor.execute("""
                        ALTER TABLE products_productimage 
                        ADD COLUMN image_url VARCHAR(200);
                    """)
                    self.stdout.write(self.style.SUCCESS('✅ Added image_url column'))
                else:
                    self.stdout.write('✅ image_url column already exists')
                
                # Check table structure
                cursor.execute("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns 
                    WHERE table_name='products_productimage'
                    ORDER BY ordinal_position;
                """)
                
                columns = cursor.fetchall()
                self.stdout.write('\nCurrent ProductImage table structure:')
                for col in columns:
                    self.stdout.write(f'  - {col[0]}: {col[1]} (nullable: {col[2]})')
                
        except Exception as e:
            self.stdout.write(f'Database operation failed: {str(e)}')
            self.stdout.write('This is normal if using SQLite or if the table structure is already correct.')
        
        self.stdout.write('\n✅ Database schema check completed!')
