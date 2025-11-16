from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
import re
from .models import Order, OrderItem
from cart.models import Cart, CartItem
from django.db.models import F, Sum, DecimalField, ExpressionWrapper

def staff_required(view_func):
    """Decorator to require staff login"""
    return user_passes_test(lambda u: u.is_staff, login_url='accounts:login')(view_func)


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
                return render(request, 'student/checkout.html', {
                    'cart': cart, 'cart_items': cart_items,
                    'payment_method': payment_method, 'mobile_number': mobile_number
                })
            mobile_pattern = r'^(09|\+639)\d{9}$'
            if not re.match(mobile_pattern, mobile_number.replace('-', '').replace(' ', '')):
                messages.error(request, 'Please enter a valid Philippine mobile number.')
                return render(request, 'student/checkout.html', {
                    'cart': cart, 'cart_items': cart_items,
                    'payment_method': payment_method, 'mobile_number': mobile_number
                })
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            payment_method=payment_method,
            transaction_id=transaction_id or mobile_number,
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
        return redirect('orders:student_orders')
    
    return render(request, 'student/checkout.html', {
        'cart': cart, 'cart_items': cart_items
    })


@login_required
def student_orders(request):
    """View for student's own orders"""
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product').order_by('-created_at')
    
    # Get or create cart for badge display
    cart, created = Cart.objects.get_or_create(
        user=request.user,
        is_active=True,
        defaults={'is_active': True}
    )
    
    return render(request, 'student/order.html', {'orders': orders, 'cart': cart})


@login_required
def order_detail(request, order_ref):
    """Order detail for students"""
    order = get_object_or_404(Order, order_ref=order_ref, user=request.user)
    return render(request, 'student/order.html', {'order': order, 'order_items': order.items.all()})


@login_required
@staff_required
def staff_orders(request):
    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'all').lower()

    orders = Order.objects.all().order_by('-created_at')

    # Filter by order_ref
    if search_query:
        orders = orders.filter(order_ref__icontains=search_query)

    if status_filter in ['pending', 'processing', 'processed', 'cancelled']:
        orders = orders.filter(status=status_filter)

    # KPIs
    pending_orders = orders.filter(status='pending').count()
    processed_orders = orders.filter(status='processed').count()
    claimed_orders = orders.filter(status='claimed').count()

    # Total revenue
    total_revenue = OrderItem.objects.aggregate(
        total=Sum(F('unit_price') * F('quantity'))
    )['total'] or 0

    context = {
        'orders': orders.prefetch_related('items__product'),
        'pending_orders': pending_orders,
        'processed_orders': processed_orders,
        'claimed_orders': claimed_orders,
        'total_revenue': total_revenue,
        'search_query': search_query,
        'status_filter': status_filter,
    }

    return render(request, 'staff/order.html', context)


@login_required
def update_order_status(request, order_ref):
    """Cycle order status (pending -> processed -> claimed)"""
    order = get_object_or_404(Order, order_ref=order_ref)

    if order.status == 'pending':
        order.status = 'processed'
    elif order.status == 'processed':
        order.status = 'claimed'

    order.save()
    return redirect('orders:staff_orders')


@login_required
@staff_required
def staff_claim(request):
    """Staff claim verification"""
    order = None
    total_amount = 0
    error_message = None

    # Get POST inputs if submitted
    order_ref_input = request.POST.get('order_id', '').strip() if request.method == 'POST' else ''
    receipt_ref_input = request.POST.get('receipt_ref', '').strip() if request.method == 'POST' else ''

    if request.method == 'POST':
        if not order_ref_input:
            error_message = "Please enter an Order ID."
        else:
            try:
                # Lookup order by order_ref and optionally transaction_id
                if receipt_ref_input:
                    order = Order.objects.get(order_ref=order_ref_input, transaction_id=receipt_ref_input)
                else:
                    order = Order.objects.get(order_ref=order_ref_input)

                # Calculate total dynamically
                total_amount = order.items.aggregate(
                    total=Sum(
                        ExpressionWrapper(F('unit_price') * F('quantity'), output_field=DecimalField())
                    )
                )['total'] or 0

            except Order.DoesNotExist:
                error_message = "Invalid Order ID or Receipt Reference."

    # Recent claimed orders (last 5 accepted claims)
    recent_claims = Order.objects.filter(status='claimed').order_by('-updated_at')[:5]

    context = {
        'order': order,
        'total_amount': total_amount,
        'error_message': error_message,
        'recent_claims': recent_claims,
        'order_id': order_ref_input,
        'receipt_ref': receipt_ref_input,
    }

    return render(request, 'staff/claim.html', context)


@login_required
@staff_required
def accept_claim(request, order_ref):
    order = get_object_or_404(Order, order_ref=order_ref)
    order.status = 'claimed'
    order.save()
    messages.success(request, f"Order {order.order_ref} has been accepted as claimed.")
    return redirect('orders:staff_orders')


@login_required
@staff_required
def reject_claim(request, order_ref):
    order = get_object_or_404(Order, order_ref=order_ref)
    order.status = 'processed'
    order.save()
    messages.warning(request, f"Order {order.order_ref} claim has been rejected.")
    return redirect('orders:staff_orders')
