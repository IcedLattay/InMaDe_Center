from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("main.urls", namespace="main")),  # Main app routes
    path("accounts/", include("accounts.urls", namespace="accounts")),  # Accounts app routes
    path("catalog/", include("catalog.urls", namespace="catalog")),  # Catalog app routes
    path("cart/", include("cart.urls", namespace="cart")),  # Cart app routes
    path("orders/", include("orders.urls", namespace="orders")),  # Orders app routes
    path("dashboard/", include("dashboard.urls", namespace="dashboard")),  # Dashboard app routes
    
]