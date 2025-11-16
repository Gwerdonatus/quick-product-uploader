from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class StoreConnection(models.Model):
    STORE_CHOICES = (
        ('shopify', 'Shopify'),
        ('woocommerce', 'WooCommerce'),
        ('custom', 'Custom API'),
    )

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stores')
    name = models.CharField(max_length=200)  # e.g., "My Shopify"
    store_type = models.CharField(max_length=32, choices=STORE_CHOICES, default='shopify')
    store_url = models.URLField()
    api_key = models.CharField(max_length=512, blank=True, null=True)
    api_secret = models.CharField(max_length=512, blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.owner} - {self.name} ({self.store_type})"


class Product(models.Model):
    UPLOAD_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('uploading', 'Uploading'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    title = models.CharField(max_length=512)
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    description = models.TextField(blank=True)
    ai_description = models.TextField(blank=True)  # AI rewritten description
    image_url = models.URLField(blank=True)
    source_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    uploaded_to_store = models.BooleanField(default=False)
    upload_status = models.CharField(max_length=16, choices=UPLOAD_STATUS_CHOICES, default='pending')
    upload_response = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} ({self.owner})"


class UploadTask(models.Model):
    STATUS_CHOICES = [
        ('queued', 'Queued'),
        ('running', 'Running'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='tasks')
    store = models.ForeignKey(StoreConnection, on_delete=models.CASCADE, related_name='tasks')
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='queued')
    attempts = models.IntegerField(default=0)
    last_error = models.TextField(blank=True, null=True)
    response = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"Task {self.id} - {self.product.title} -> {self.store.name}"
