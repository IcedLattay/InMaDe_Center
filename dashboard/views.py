from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from orders.models import Order, OrderItem
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from cart.models import Cart
from accounts.decorators import staff_required


@login_required
def student_dashboard(request):
    """Student dashboard view"""
    if request.user.is_staff:
        return redirect('dashboard:staff_dashboard')
    
    # Get or create cart for badge display
    cart, created = Cart.objects.get_or_create(
        user=request.user,
        is_active=True,
        defaults={'is_active': True}
    )
    
    # Get or create profile for the user
    from accounts.models import Profile
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    # Get user's orders statistics
    user_orders = Order.objects.filter(user=request.user)
    # Pending orders: status is pending or processing (not yet ready to claim)
    pending_orders = user_orders.filter(status__in=['pending', 'processing']).count()
    # Completed orders: orders that have been claimed
    completed_orders = user_orders.filter(is_claimed=True).count()
    
    # Calculate total spent (only for claimed orders)
    claimed_orders = user_orders.filter(is_claimed=True).prefetch_related('items')
    total_spent = sum(
        item.unit_price * item.quantity
        for order in claimed_orders
        for item in order.items.all()
    )
    
    # Get recent activity (latest 5 orders)
    recent_orders = user_orders.prefetch_related('items__product').order_by('-created_at')[:5]
    
    return render(request, 'student/dashboard.html', {
        'user': request.user,
        'cart': cart,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'total_spent': total_spent,
        'recent_orders': recent_orders,
    })


@staff_required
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
        'active_page': 'dashboard',
    }

    return render(request, 'staff/dashboard.html', context)

