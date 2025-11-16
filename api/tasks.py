from celery import shared_task
import requests
from django.conf import settings
from .models import UploadTask, Product
import json
from openai import OpenAI


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def push_product_to_store(self, task_id):
    try:
        task = UploadTask.objects.get(id=task_id)
        product = task.product
        store = task.store
        task.attempts += 1
        task.status = 'running'
        task.save()

        payload = {
            "title": product.title,
            "body_html": product.ai_description or product.description,
            "price": str(product.price or 0),
            "images": [{"src": product.image_url}] if product.image_url else []
        }

        # Shopify
        if store.store_type == 'shopify':
            endpoint = f"{store.store_url.rstrip('/')}/admin/api/2025-01/products.json"
            headers = {"Content-Type": "application/json", "X-Shopify-Access-Token": store.api_key or ""}
            r = requests.post(endpoint, headers=headers, json={"product": payload}, timeout=30)
            resp = r.json() if r.headers.get('content-type', '').startswith('application') else {"status": r.text}
            if r.status_code in (200, 201):
                task.status = 'success'
                task.response = resp
                task.save()
                product.uploaded_to_store = True
                product.upload_status = 'success'
                product.upload_response = resp
                product.save()
                return resp
            else:
                task.last_error = json.dumps({"status": r.status_code, "body": resp})
                task.status = 'failed'
                task.response = resp
                task.save()
                raise Exception(f"Shopify upload failed: {r.status_code}")

        # WooCommerce
        if store.store_type == 'woocommerce':
            endpoint = f"{store.store_url.rstrip('/')}/wp-json/wc/v3/products"
            auth = (store.api_key or "", store.api_secret or "")
            r = requests.post(endpoint, auth=auth, json={
                "name": product.title,
                "type": "simple",
                "regular_price": str(product.price or 0),
                "description": product.ai_description or product.description,
                "images": [{"src": product.image_url}] if product.image_url else []
            }, timeout=30)
            resp = r.json()
            if r.status_code in (200, 201):
                task.status = 'success'
                task.response = resp
                task.save()
                product.uploaded_to_store = True
                product.upload_status = 'success'
                product.upload_response = resp
                product.save()
                return resp
            else:
                task.last_error = json.dumps({"status": r.status_code, "body": resp})
                task.status = 'failed'
                task.response = resp
                task.save()
                raise Exception(f"WooCommerce upload failed: {r.status_code}")

        # Custom API
        if store.store_type == 'custom':
            endpoint = store.api_key or store.store_url
            r = requests.post(endpoint, json=payload, timeout=30)
            resp = r.json() if r.headers.get('content-type', '').startswith('application') else {"status": r.text}
            if r.status_code in (200, 201):
                task.status = 'success'
                task.response = resp
                task.save()
                product.uploaded_to_store = True
                product.upload_status = 'success'
                product.upload_response = resp
                product.save()
                return resp
            else:
                task.last_error = json.dumps({"status": r.status_code, "body": resp})
                task.status = 'failed'
                task.response = resp
                task.save()
                raise Exception("Custom store upload failed")

        task.status = 'failed'
        task.last_error = 'Unknown store type'
        task.save()
        raise Exception("Unknown store type")

    except Exception as exc:
        raise self.retry(exc=exc)


@shared_task
def ai_rewrite_description(product_id):
    product = Product.objects.get(id=product_id)
    if not settings.OPENAI_API_KEY:
        return None
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    prompt = f"Rewrite this product description to be persuasive, SEO-friendly, and short:\n\nTitle: {product.title}\n\nDescription: {product.description}"
    try:
        response = client.responses.create(model="gpt-5-nano", input=prompt, store=True)
        new_desc = response.output_text.strip()
        product.ai_description = new_desc
        product.save()
        return new_desc
    except Exception as e:
        return str(e)
