from rest_framework import serializers
from .models import Category, Product, ProductImage, Review, ProductVariant
from django.contrib.auth.models import User
from django.conf import settings


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']


class CategorySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image']

    def get_image(self, obj):
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return f"{settings.MEDIA_URL}{obj.image}"
        return None


class ProductImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'is_primary']

    def get_image(self, obj):
        try:
            # Use the safe image_display_url property first
            image_url = obj.image_display_url
            if image_url:
                # If it's already a full URL, return it
                if image_url.startswith(('http://', 'https://')):
                    return image_url

                # If it's a relative URL, make it absolute
                request = self.context.get('request')
                if request:
                    return request.build_absolute_uri(image_url)

                # If no request object, construct URL manually
                base_url = getattr(settings, 'BASE_URL', 'http://localhost:8000')
                return f"{base_url.rstrip('/')}{image_url}"

            # If no image available, return placeholder
            return "https://via.placeholder.com/400x400?text=No+Image"

        except Exception as e:
            print(f"Error getting image URL for {obj}: {str(e)}")
            return "https://via.placeholder.com/400x400?text=No+Image"

    def validate_image(self, value):
        """
        Additional validation for image uploads
        """
        # The model validator will handle basic validation
        # This method could be expanded for more complex validations
        return value


class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = [
            'id', 'variant_id', 'title', 'color', 'size',
            'gender', 'price', 'is_available'
        ]


class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'user', 'rating', 'comment', 'created_at']
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class ProductListSerializer(serializers.ModelSerializer):
    categories = CategorySerializer(many=True, read_only=True)
    main_image = serializers.SerializerMethodField()
    discount_percentage = serializers.IntegerField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'price', 'compare_price',
            'discount_percentage', 'stock', 'categories',
            'is_featured', 'main_image', 'created_at'
        ]

    def get_main_image(self, obj):
        if obj.images.exists():
            image = obj.images.filter(is_primary=True).first() or obj.images.first()
            try:
                # Use the safe image_display_url property
                image_url = image.image_display_url
                if image_url:
                    # If it's already a full URL, return it
                    if image_url.startswith(('http://', 'https://')):
                        final_url = image_url
                    else:
                        # If it's a relative URL, make it absolute
                        request = self.context.get('request')
                        if request:
                            final_url = request.build_absolute_uri(image_url)
                        else:
                            # If no request object, construct URL manually
                            base_url = getattr(settings, 'BASE_URL', 'http://localhost:8000')
                            final_url = f"{base_url.rstrip('/')}{image_url}"
                else:
                    # No image available
                    final_url = "https://via.placeholder.com/400x400?text=No+Image"

                return {
                    'id': image.id,
                    'image': final_url,
                    'alt_text': image.alt_text or "Product image"
                }
            except Exception as e:
                # Handle potential errors with image URLs
                print(f"Error getting image URL for product {obj.name}: {str(e)}")
                # Return a placeholder if all else fails
                return {
                    'id': image.id if image else None,
                    'image': "https://via.placeholder.com/400x400?text=No+Image",
                    'alt_text': "Image not available"
                }
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    categories = CategorySerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()
    discount_percentage = serializers.IntegerField(read_only=True)
    variants = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'price',
            'compare_price', 'discount_percentage', 'stock',
            'categories', 'is_featured', 'images', 'reviews',
            'average_rating', 'created_at', 'updated_at',
            'printify_id', 'variants'
        ]

    def get_variants(self, obj):
        """
        Return the product variants
        """
        # First try to get actual ProductVariant objects
        if hasattr(obj, 'variants') and obj.variants.exists():
            serializer = ProductVariantSerializer(obj.variants.all(), many=True)
            return serializer.data

        # Fallback to variants_json if no ProductVariant objects exist
        if obj.variants_json:
            return obj.variants_json

        return []

    def get_average_rating(self, obj):
        if obj.reviews.exists():
            total = sum(review.rating for review in obj.reviews.all())
            return round(total / obj.reviews.count(), 1)
        return 0


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'name', 'description', 'price', 'compare_price',
            'stock', 'categories', 'is_featured', 'is_active'
        ]

    def validate(self, data):
        # Validate that compare_price is greater than price if provided
        if 'compare_price' in data and data['compare_price'] is not None:
            if data['compare_price'] <= data.get('price', 0):
                data['compare_price'] = None
        return data