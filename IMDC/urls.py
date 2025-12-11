from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("main.urls", namespace="main")),  # Main app routes
    path("accounts/", include("accounts.urls", namespace="accounts")),  # Accounts app routes
    path("catalog/", include("catalog.urls", namespace="catalog")),  # Catalog app routes
    path("cart/", include("cart.urls", namespace="cart")),  # Cart app routes
    path("orders/", include("orders.urls", namespace="orders")),  # Orders app routes
    path("dashboard/", include("dashboard.urls", namespace="dashboard")),  # Dashboard app routes
    path("products/", include("products.urls", namespace="products")),  # Products app routes
    path("notifications/", include("core.urls", namespace="core")),  # Notifications (core) routes
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)