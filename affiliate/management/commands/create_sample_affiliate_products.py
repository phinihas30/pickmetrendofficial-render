# -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from affiliate.models import AffiliateProduct


class Command(BaseCommand):
    help = 'Create sample affiliate products for testing'

    def handle(self, *args, **options):
        try:
            # Check if the affiliate tables exist
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 FROM affiliate_affiliateproduct LIMIT 1;")
        except Exception as e:
            self.stdout.write(
                self.style.WARNING(f'Affiliate tables not ready yet: {e}')
            )
            self.stdout.write(
                self.style.WARNING('Skipping sample data creation. Tables will be created on next deployment.')
            )
            return

        sample_products = [
            {
                'title': 'Apple iPhone 15 Pro Max (256GB) - Natural Titanium',
                'image_url': 'https://m.media-amazon.com/images/I/81dT7CUY6GL._SL1500_.jpg',
                'price': '₹1,34,900',
                'affiliate_link': 'https://amzn.to/3YourAffiliateLink1',
                'reward_tokens': 5,
            },
            {
                'title': 'Samsung Galaxy S24 Ultra 5G (Titanium Gray, 12GB, 256GB)',
                'image_url': 'https://m.media-amazon.com/images/I/71Ej1P4zNbL._SL1500_.jpg',
                'price': '₹1,29,999',
                'affiliate_link': 'https://amzn.to/3YourAffiliateLink2',
                'reward_tokens': 5,
            },
            {
                'title': 'Sony WH-1000XM5 Wireless Noise Canceling Headphones',
                'image_url': 'https://m.media-amazon.com/images/I/61+btTzpKuL._SL1500_.jpg',
                'price': '₹29,990',
                'affiliate_link': 'https://amzn.to/3YourAffiliateLink3',
                'reward_tokens': 3,
            },
            {
                'title': 'Apple MacBook Air M2 Chip (13-inch, 8GB RAM, 256GB SSD)',
                'image_url': 'https://m.media-amazon.com/images/I/71jG+e7roXL._SL1500_.jpg',
                'price': '₹99,900',
                'affiliate_link': 'https://amzn.to/3YourAffiliateLink4',
                'reward_tokens': 8,
            },
            {
                'title': 'boAt Airdopes 141 Bluetooth Truly Wireless in Ear Earbuds',
                'image_url': 'https://m.media-amazon.com/images/I/61KKzCG+AFL._SL1500_.jpg',
                'price': '₹1,299',
                'affiliate_link': 'https://amzn.to/3YourAffiliateLink5',
                'reward_tokens': 1,
            },
            {
                'title': 'Amazon Echo Dot (5th Gen) Smart Speaker with Alexa',
                'image_url': 'https://m.media-amazon.com/images/I/714Rq4k05UL._SL1500_.jpg',
                'price': '₹4,499',
                'affiliate_link': 'https://amzn.to/3YourAffiliateLink6',
                'reward_tokens': 2,
            },
            {
                'title': 'Fire TV Stick 4K Max streaming device',
                'image_url': 'https://m.media-amazon.com/images/I/51TjJOTfslL._SL1000_.jpg',
                'price': '₹4,999',
                'affiliate_link': 'https://amzn.to/3YourAffiliateLink7',
                'reward_tokens': 2,
            },
            {
                'title': 'Xiaomi 11T Pro 5G (Meteorite Gray, 8GB RAM, 128GB Storage)',
                'image_url': 'https://m.media-amazon.com/images/I/71BpbI0lPWL._SL1500_.jpg',
                'price': '₹34,999',
                'affiliate_link': 'https://amzn.to/3YourAffiliateLink8',
                'reward_tokens': 4,
            },
        ]

        created_count = 0
        for product_data in sample_products:
            product, created = AffiliateProduct.objects.get_or_create(
                title=product_data['title'],
                defaults=product_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created product: {product.title}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Product already exists: {product.title}')
                )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} new affiliate products!')
        )
