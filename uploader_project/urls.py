from django.contrib import admin
from django.urls import path
from api import views as api_views
from rest_framework.authtoken import views as drf_views
from api.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/upload/', api_views.UploadProductView.as_view(), name='api-upload'),
    path('api/stores/', api_views.StoreConnectionView.as_view(), name='api-stores'),
    path('api/tasks/<int:pk>/retry/', api_views.UploadTaskRetryView.as_view(), name='api-task-retry'),
    path('api/products/<int:pk>/ai_rewrite/', api_views.AIRewriteView.as_view(), name='api-ai-rewrite'),
    path('api-token-auth/', drf_views.obtain_auth_token, name='api-token-auth'),
    path('', home),
]
