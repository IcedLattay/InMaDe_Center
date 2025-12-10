from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from orders.models import Order, OrderItem
from django.db.models import Sum, F, DecimalField, ExpressionWrapper, Count
from django.db.models.functions import TruncDate, TruncMonth
from cart.models import Cart
from accounts.decorators import staff_required
from datetime import datetime, timedelta
from decimal import Decimal
import json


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
    all_orders = Order.objects.all()
    pending_orders = all_orders.filter(status='pending').count()
    processing_orders = all_orders.filter(status='processing').count()
    processed_orders = all_orders.filter(status='processed').count()
    claimed_orders = all_orders.filter(is_claimed=True).count()

    # Calculate total revenue from claimed orders
    claimed_orders_qs = all_orders.filter(is_claimed=True).prefetch_related('items')
    total_revenue = sum(
        item.unit_price * item.quantity
        for order in claimed_orders_qs
        for item in order.items.all()
    )

    # Recent orders (latest 10)
    recent_orders = all_orders.select_related('user').prefetch_related('items').order_by('-created_at')[:10]

    # Calculate order totals for recent orders
    for order in recent_orders:
        order.total = sum(item.unit_price * item.quantity for item in order.items.all())

    # Revenue by day (last 7 days)
    today = datetime.now().date()
    seven_days_ago = today - timedelta(days=6)
    
    daily_revenue = {}
    for i in range(7):
        date = seven_days_ago + timedelta(days=i)
        daily_revenue[date.strftime('%Y-%m-%d')] = Decimal('0.00')
    
    claimed_by_date = claimed_orders_qs.filter(claimed_at__date__gte=seven_days_ago)
    for order in claimed_by_date:
        date_key = order.claimed_at.date().strftime('%Y-%m-%d')
        if date_key in daily_revenue:
            order_total = sum(item.unit_price * item.quantity for item in order.items.all())
            daily_revenue[date_key] += order_total

    # Revenue by month (last 6 months)
    six_months_ago = today - timedelta(days=180)
    
    monthly_revenue = {}
    current_date = six_months_ago.replace(day=1)
    while current_date <= today:
        month_key = current_date.strftime('%Y-%m')
        monthly_revenue[month_key] = Decimal('0.00')
        # Move to next month
        if current_date.month == 12:
            current_date = current_date.replace(year=current_date.year + 1, month=1)
        else:
            current_date = current_date.replace(month=current_date.month + 1)
    
    claimed_by_month = claimed_orders_qs.filter(claimed_at__date__gte=six_months_ago)
    for order in claimed_by_month:
        month_key = order.claimed_at.date().strftime('%Y-%m')
        if month_key in monthly_revenue:
            order_total = sum(item.unit_price * item.quantity for item in order.items.all())
            monthly_revenue[month_key] += order_total

    # Order status distribution
    status_distribution = {
        'Pending': pending_orders,
        'Processing': processing_orders,
        'Ready to Claim': processed_orders,
        'Claimed': claimed_orders,
    }

    # Convert to JSON for charts
    daily_labels = [date.strftime('%b %d') for date in sorted([datetime.strptime(d, '%Y-%m-%d').date() for d in daily_revenue.keys()])]
    daily_values = [float(daily_revenue[date]) for date in sorted(daily_revenue.keys())]
    
    monthly_labels = []
    for month_key in sorted(monthly_revenue.keys()):
        date_obj = datetime.strptime(month_key, '%Y-%m')
        monthly_labels.append(date_obj.strftime('%b %Y'))
    monthly_values = [float(monthly_revenue[month]) for month in sorted(monthly_revenue.keys())]

    context = {
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'processed_orders': processed_orders,
        'claimed_orders': claimed_orders,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'daily_labels': json.dumps(daily_labels),
        'daily_values': json.dumps(daily_values),
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_values': json.dumps(monthly_values),
        'status_labels': json.dumps(list(status_distribution.keys())),
        'status_values': json.dumps(list(status_distribution.values())),
        'active_page': 'dashboard',
    }

    return render(request, 'staff/dashboard.html', context)

