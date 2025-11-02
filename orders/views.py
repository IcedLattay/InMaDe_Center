from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import re
from .models import Order, OrderItem
from cart.models import Cart, CartItem


@login_required
def checkout_view(request):
    """Checkout view"""
    cart = Cart.objects.filter(user=request.user, is_active=True).first()
    
    if not cart or not cart.items.exists():
        messages.warning(request, 'Your cart is empty')
        return redirect('catalog:catalog')
    
    cart_items = cart.items.select_related('product').all()
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        mobile_number = request.POST.get('mobile_number', '').strip()
        transaction_id = request.POST.get('transaction_id', '')
        
        # Validate mobile number for e-wallet payments
        e_wallet_methods = [Order.PaymentMethod.GCASH, Order.PaymentMethod.PAYMAYA]
        if payment_method in e_wallet_methods:
            if not mobile_number:
                messages.error(request, 'Mobile number is required for e-wallet payments')
                context = {
                    'cart': cart,
                    'cart_items': cart_items,
                    'user': request.user,
                    'payment_method': payment_method,
                    'mobile_number': mobile_number,
                }
                return render(request, 'student/checkout.html', context)
            
            # Basic mobile number validation (Philippines format)
            mobile_pattern = r'^(09|\+639)\d{9}$'
            if not re.match(mobile_pattern, mobile_number.replace('-', '').replace(' ', '')):
                messages.error(request, 'Please enter a valid Philippine mobile number (e.g., 09123456789 or +639123456789)')
                context = {
                    'cart': cart,
                    'cart_items': cart_items,
                    'user': request.user,
                    'payment_method': payment_method,
                    'mobile_number': mobile_number,
                }
                return render(request, 'student/checkout.html', context)
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            payment_method=payment_method,
            transaction_id=transaction_id or mobile_number,  # Use mobile number as transaction ID for e-wallets
            status=Order.Status.PENDING
        )
        
        # Create order items
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                unit_price=cart_item.product.price
            )
        
        # Deactivate cart
        cart.is_active = False
        cart.save()
        
        messages.success(request, 'Order placed successfully!')
        return redirect('orders:student_orders')  # Redirect to Order History
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'user': request.user,
    }
    return render(request, 'student/checkout.html', context)


@login_required
def student_orders(request):
    """Student order history view"""
    orders = Order.objects.filter(user=request.user).select_related('user').prefetch_related('items__product').order_by('-created_at')
    
    context = {
        'orders': orders,
        'user': request.user,
    }
    return render(request, 'student/order.html', context)


@login_required
def order_detail(request, order_id):
    """Order detail view"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = order.items.select_related('product').all()
    
    context = {
        'order': order,
        'order_items': order_items,
        'user': request.user,
    }
    return render(request, 'student/order.html', context)


@login_required
def staff_orders(request):
    """Staff order management view"""
    if not request.user.is_staff:
        return redirect('dashboard:student_dashboard')
    
    status_filter = request.GET.get('status')
    orders = Order.objects.all().order_by('-created_at')
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    context = {
        'orders': orders,
        'user': request.user,
    }
    return render(request, 'staff/order.html', context)


@login_required
def staff_claim(request):
    """Staff claim/process order view"""
    if not request.user.is_staff:
        return redirect('dashboard:student_dashboard')
    
    pending_orders = Order.objects.filter(status=Order.Status.PENDING).order_by('created_at')
    processing_orders = Order.objects.filter(status=Order.Status.PROCESSING).order_by('created_at')
    
    context = {
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'user': request.user,
    }
    return render(request, 'staff/claim.html', context)
