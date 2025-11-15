from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from orders.models import Order, OrderItem
from django.db.models import Sum, F, DecimalField, ExpressionWrapper



@login_required
def student_dashboard(request):
    """Student dashboard view"""
    if request.user.is_staff:
        return redirect('dashboard:staff_dashboard')
    return render(request, 'student/dashboard.html', {
        'user': request.user
    })


@login_required
def staff_dashboard(request):
    # Orders stats
    pending_orders = Order.objects.filter(status='pending').count()
    processed_orders = Order.objects.filter(status='processed').count()
    claimed_orders = Order.objects.filter(status='claimed').count()

    # Calculate total revenue manually
    claimed_orders_qs = Order.objects.filter(status='claimed').prefetch_related('items__product')
    total_revenue = sum(
        item.product.price * item.quantity
        for order in claimed_orders_qs
        for item in order.items.all()
    )

    # Recent orders (latest 5)
    recent_orders = Order.objects.all().prefetch_related('items__product').order_by('-created_at')[:5]

    context = {
        'pending_orders': pending_orders,
        'processed_orders': processed_orders,
        'claimed_orders': claimed_orders,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
    }

    return render(request, 'staff/dashboard.html', context)

