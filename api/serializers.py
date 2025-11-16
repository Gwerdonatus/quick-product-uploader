from rest_framework import serializers
from .models import Product, StoreConnection, UploadTask


class StoreConnectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StoreConnection
        fields = ['id', 'name', 'store_type', 'store_url', 'api_key', 'api_secret', 'notes', 'created_at']
        read_only_fields = ['id', 'created_at']


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'id', 'title', 'price', 'description', 'ai_description',
            'image_url', 'source_url', 'created_at', 'uploaded_to_store',
            'upload_status', 'upload_response'
        ]
        read_only_fields = [
            'id', 'created_at', 'uploaded_to_store', 'upload_status', 'upload_response', 'ai_description'
        ]


class UploadTaskSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    store = StoreConnectionSerializer(read_only=True)

    class Meta:
        model = UploadTask
        fields = ['id', 'product', 'store', 'created_at', 'status', 'attempts', 'last_error', 'response']
