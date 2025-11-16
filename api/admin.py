# api/admin.py
from django.contrib import admin
from .models import Product, StoreConnection, UploadTask

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'owner', 'price', 'upload_status', 'uploaded_to_store', 'created_at')
    search_fields = ('title', 'owner__username', 'source_url')

@admin.register(StoreConnection)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'owner', 'store_type', 'store_url', 'created_at')
    search_fields = ('name', 'owner__username', 'store_url')

@admin.register(UploadTask)
class UploadTaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'store', 'status', 'attempts', 'created_at')
