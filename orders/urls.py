from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.student_orders, name='student_orders'),
    path('order/<str:order_ref>/', views.order_detail, name='order_detail'),
    path('staff/orders/', views.staff_orders, name='staff_orders'),
    path('staff/orders/<str:order_ref>/', views.order_details, name='order_details'),
    path('staff/update/<str:order_ref>/', views.update_order_status, name='update_order_status'),
    path('staff/cancel/<str:order_ref>/', views.cancel_order, name='cancel_order'),
    path('staff/verify-payment/<str:order_ref>/', views.verify_payment, name='verify_payment'),
    path('staff/claim/', views.staff_claim, name='staff_claim'),
    path('staff/claim/accept/<str:order_ref>/', views.accept_claim, name='accept_claim'),
    path('staff/claim/reject/<str:order_ref>/', views.reject_claim, name='reject_claim'),
    path('staff/export-csv/', views.export_orders_csv, name='export_orders_csv'),
]
