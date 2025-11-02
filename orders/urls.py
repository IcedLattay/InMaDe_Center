from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.student_orders, name='student_orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('staff/orders/', views.staff_orders, name='staff_orders'),
    path('staff/claim/', views.staff_claim, name='staff_claim'),
]

