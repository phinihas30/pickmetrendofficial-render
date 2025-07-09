from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Fix affiliate migration issues by clearing conflicting migration records'

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            try:
                # Clear any conflicting migration records for affiliate app
                cursor.execute("""
                    DELETE FROM django_migrations 
                    WHERE app = 'affiliate' 
                    AND name IN (
                        '0001_fix_affiliate_link_length',
                        '0002_increase_affiliate_link_length',
                        '0003_merge_affiliate_migrations'
                    );
                """)
                
                deleted_count = cursor.rowcount
                self.stdout.write(
                    self.style.SUCCESS(f'Deleted {deleted_count} conflicting migration records')
                )
                
                # Check current affiliate_link field length
                cursor.execute("""
                    SELECT character_maximum_length 
                    FROM information_schema.columns 
                    WHERE table_name = 'affiliate_affiliateproduct' 
                    AND column_name = 'affiliate_link';
                """)
                
                result = cursor.fetchone()
                if result:
                    current_length = result[0]
                    self.stdout.write(f'Current affiliate_link field length: {current_length}')
                    
                    if current_length and current_length < 1000:
                        self.stdout.write(
                            self.style.WARNING('Field needs to be expanded to 1000 characters')
                        )
                    else:
                        self.stdout.write(
                            self.style.SUCCESS('Field is already 1000 characters or more')
                        )
                else:
                    self.stdout.write(
                        self.style.ERROR('affiliate_affiliateproduct table or affiliate_link column not found')
                    )
                    
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error: {str(e)}')
                )
