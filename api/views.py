from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Product, StoreConnection, UploadTask
from .serializers import ProductSerializer, StoreConnectionSerializer, UploadTaskSerializer
from django.shortcuts import get_object_or_404
from .tasks import push_product_to_store, ai_rewrite_description
from django.conf import settings
from openai import OpenAI
from django.http import HttpResponse


class StoreConnectionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        stores = StoreConnection.objects.filter(owner=request.user)
        data = StoreConnectionSerializer(stores, many=True).data
        return Response(data)

    def post(self, request):
        serializer = StoreConnectionSerializer(data=request.data)
        if serializer.is_valid():
            sc = serializer.save(owner=request.user)
            return Response(StoreConnectionSerializer(sc).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UploadProductView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        data = request.data.get('product') or request.data
        serializer = ProductSerializer(data=data)
        if not serializer.is_valid():
            return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        product = serializer.save(owner=request.user)

        # AI Rewrite
        ai_rewrite = request.data.get('ai_rewrite', False)
        if ai_rewrite and settings.OPENAI_API_KEY:
            ai_rewrite_description.delay(product.id)

        # Push to store
        store_id = request.data.get('store_id')
        if store_id:
            store = get_object_or_404(StoreConnection, id=store_id, owner=request.user)
            task = UploadTask.objects.create(product=product, store=store)
            push_product_to_store.delay(task.id)
            return Response(
                {
                    'message': 'Product saved and upload scheduled',
                    'product': ProductSerializer(product).data,
                    'task_id': task.id
                },
                status=status.HTTP_201_CREATED
            )

        return Response({'message': 'Product saved', 'product': ProductSerializer(product).data},
                        status=status.HTTP_201_CREATED)


class UploadTaskRetryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        task = get_object_or_404(UploadTask, id=pk, product__owner=request.user)
        task.status = 'queued'
        task.attempts = 0
        task.save()
        push_product_to_store.delay(task.id)
        return Response({'message': 'Retry scheduled'}, status=status.HTTP_200_OK)


class AIRewriteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        product = get_object_or_404(Product, id=pk, owner=request.user)
        if not settings.OPENAI_API_KEY:
            return Response({'error': 'AI key not configured'}, status=400)

        try:
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            prompt = (
                f"Rewrite this product description to be persuasive, SEO-friendly, and short:\n\n"
                f"Title: {product.title}\n\n"
                f"Description: {product.description}"
            )
            response = client.responses.create(
                model="gpt-5-nano",
                input=prompt,
                store=True
            )
            new_desc = response.output_text.strip()
            product.ai_description = new_desc
            product.save()
            return Response({'message': 'Description rewritten', 'description': new_desc})
        except Exception as e:
            return Response({'error': str(e)}, status=500)


def home(request):
    return HttpResponse("Welcome to Quick Product Uploader API")
