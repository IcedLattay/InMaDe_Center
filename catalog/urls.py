from django.urls import path
from . import views

app_name = 'catalog'

urlpatterns = [
    path('', views.catalog_view, name='catalog'),
    path('products/', views.catalog_products_partial, name='products_partial'),
    path('logs/', views.logs, name='logs'),
]
