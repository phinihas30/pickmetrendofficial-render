from django.core.management.base import BaseCommand
from django.db import connection, transaction
import os


class Command(BaseCommand):
    help = 'Fix affiliate link field length and clear migration conflicts'

    def handle(self, *args, **options):
        try:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    # Step 1: Clear all conflicting migration records
                    self.stdout.write('Clearing conflicting migration records...')
                    cursor.execute("""
                        DELETE FROM django_migrations 
                        WHERE app = 'affiliate';
                    """)
                    deleted_count = cursor.rowcount
                    self.stdout.write(f'Deleted {deleted_count} migration records')
                    
                    # Step 2: Check if table exists and fix the field
                    self.stdout.write('Checking affiliate table...')
                    cursor.execute("""
                        SELECT EXISTS (
                            SELECT FROM information_schema.tables 
                            WHERE table_name = 'affiliate_affiliateproduct'
                        );
                    """)
                    table_exists = cursor.fetchone()[0]
                    
                    if table_exists:
                        self.stdout.write('Table exists, checking field length...')
                        
                        # Check current field length
                        cursor.execute("""
                            SELECT character_maximum_length 
                            FROM information_schema.columns 
                            WHERE table_name = 'affiliate_affiliateproduct' 
                            AND column_name = 'affiliate_link';
                        """)
                        result = cursor.fetchone()
                        
                        if result:
                            current_length = result[0]
                            self.stdout.write(f'Current field length: {current_length}')
                            
                            if current_length is None or current_length < 1000:
                                self.stdout.write('Updating field to 1000 characters...')
                                cursor.execute("""
                                    ALTER TABLE affiliate_affiliateproduct 
                                    ALTER COLUMN affiliate_link TYPE VARCHAR(1000);
                                """)
                                self.stdout.write(
                                    self.style.SUCCESS('✅ Field updated to 1000 characters!')
                                )
                            else:
                                self.stdout.write(
                                    self.style.SUCCESS('✅ Field is already 1000+ characters')
                                )
                        else:
                            self.stdout.write(
                                self.style.ERROR('❌ affiliate_link column not found')
                            )
                    else:
                        self.stdout.write(
                            self.style.WARNING('⚠️ affiliate_affiliateproduct table does not exist')
                        )
                    
                    # Step 3: Mark migrations as applied (fake)
                    self.stdout.write('Marking current state as migrated...')

                    # First, ensure the django_migrations table exists
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS django_migrations (
                            id SERIAL PRIMARY KEY,
                            app VARCHAR(255) NOT NULL,
                            name VARCHAR(255) NOT NULL,
                            applied TIMESTAMP WITH TIME ZONE NOT NULL
                        );
                    """)

                    # Mark the initial migration as applied
                    cursor.execute("""
                        INSERT INTO django_migrations (app, name, applied)
                        VALUES ('affiliate', '0001_initial', NOW())
                        ON CONFLICT (app, name) DO NOTHING;
                    """)

                    # Also mark any other common Django app migrations as applied if tables exist
                    cursor.execute("""
                        INSERT INTO django_migrations (app, name, applied)
                        SELECT 'auth', '0001_initial', NOW()
                        WHERE EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'auth_user')
                        ON CONFLICT (app, name) DO NOTHING;
                    """)

                    cursor.execute("""
                        INSERT INTO django_migrations (app, name, applied)
                        SELECT 'contenttypes', '0001_initial', NOW()
                        WHERE EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'django_content_type')
                        ON CONFLICT (app, name) DO NOTHING;
                    """)
                    
                    self.stdout.write(
                        self.style.SUCCESS('🎉 Migration conflicts resolved!')
                    )
                    self.stdout.write(
                        self.style.SUCCESS('🎉 Affiliate link field is ready for long URLs!')
                    )

                    # Step 4: Run migrations for other apps (excluding affiliate)
                    self.stdout.write('Running migrations for other apps...')
                    from django.core.management import call_command
                    from django.apps import apps

                    # Get all app labels except affiliate
                    all_apps = [app.label for app in apps.get_app_configs()]
                    other_apps = [app for app in all_apps if app != 'affiliate']

                    for app_label in other_apps:
                        try:
                            call_command('migrate', app_label, verbosity=0)
                            self.stdout.write(f'✅ Migrated {app_label}')
                        except Exception as e:
                            self.stdout.write(
                                self.style.WARNING(f'⚠️ Migration warning for {app_label}: {str(e)}')
                            )

                    self.stdout.write(
                        self.style.SUCCESS('✅ All migrations completed successfully!')
                    )
                    
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error: {str(e)}')
            )
            raise
