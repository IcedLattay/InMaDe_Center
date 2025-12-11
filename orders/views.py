from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.db.models import Q
import re
import json
from datetime import datetime, timedelta
from .models import Order, OrderItem
from cart.models import Cart, CartItem
from django.db.models import F, Sum, DecimalField, ExpressionWrapper, Count
from accounts.decorators import staff_required
from catalog.models import CatalogLog
from core.utils import create_notification, notify_staff_all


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
        transaction_id = request.POST.get('transaction_id', '').strip()
        payment_receipt = request.FILES.get('payment_receipt')
        
        # Validate GCash payment - require receipt and reference number
        if payment_method == Order.PaymentMethod.GCASH:
            if not mobile_number:
                messages.error(request, 'Mobile number is required for GCash payments')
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
            
            if not transaction_id:
                messages.error(request, 'GCash reference number is required')
                return render(request, 'student/checkout.html', {
                    'cart': cart, 'cart_items': cart_items,
                    'payment_method': payment_method, 'mobile_number': mobile_number
                })
            
            if not payment_receipt:
                messages.error(request, 'Please upload your GCash payment receipt')
                return render(request, 'student/checkout.html', {
                    'cart': cart, 'cart_items': cart_items,
                    'payment_method': payment_method, 'mobile_number': mobile_number
                })
        
        # Validate PayMaya payment - require mobile number, reference number, and receipt
        elif payment_method == Order.PaymentMethod.PAYMAYA:
            if not mobile_number:
                messages.error(request, 'Mobile number is required for PayMaya payments')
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
            
            if not transaction_id:
                messages.error(request, 'PayMaya reference number is required')
                return render(request, 'student/checkout.html', {
                    'cart': cart, 'cart_items': cart_items,
                    'payment_method': payment_method, 'mobile_number': mobile_number
                })
            
            if not payment_receipt:
                messages.error(request, 'Please upload your PayMaya payment receipt')
                return render(request, 'student/checkout.html', {
                    'cart': cart, 'cart_items': cart_items,
                    'payment_method': payment_method, 'mobile_number': mobile_number
                })
        
        # Validate Pay Onsite payment - require reference number and receipt
        elif payment_method == Order.PaymentMethod.ONSITE:
            if not transaction_id:
                messages.error(request, 'Acknowledgement receipt number is required for Pay Onsite')
                return render(request, 'student/checkout.html', {
                    'cart': cart, 'cart_items': cart_items,
                    'payment_method': payment_method
                })
            
            if not payment_receipt:
                messages.error(request, 'Please upload your acknowledgement receipt for verification')
                return render(request, 'student/checkout.html', {
                    'cart': cart, 'cart_items': cart_items,
                    'payment_method': payment_method
                })
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            payment_method=payment_method,
            transaction_id=transaction_id or mobile_number,
            status=Order.Status.PENDING,
            payment_receipt=payment_receipt,
            payment_verified=False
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
        
        if payment_method == Order.PaymentMethod.GCASH:
            messages.success(request, 'Order placed! Your payment is pending verification by staff.')
        else:
            messages.success(request, 'Order placed successfully!')

        # Notify staff about new order
        try:
            notify_staff_all(
                type='order_placed',
                title=f'New order {order.order_ref}',
                message=f'New order {order.order_ref} placed by {request.user.username}',
                order_ref=order.order_ref,
            )
        except Exception:
            # Don't break checkout flow on notification errors
            pass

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
    date_filter = request.GET.get('date', 'all').lower()
    payment_filter = request.GET.get('payment', 'all').lower()

    # Base queryset
    orders = Order.objects.all().select_related('user').prefetch_related('items__product').order_by('-created_at')

    # Search by order_ref or user
    if search_query:
        orders = orders.filter(
            Q(order_ref__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query)
        )

    # Filter by status
    if status_filter in ['pending', 'processing', 'processed', 'cancelled']:
        orders = orders.filter(status=status_filter)

    # Filter by date range
    if date_filter == 'today':
        orders = orders.filter(created_at__date=datetime.now().date())
    elif date_filter == 'week':
        orders = orders.filter(created_at__gte=datetime.now() - timedelta(days=7))
    elif date_filter == 'month':
        orders = orders.filter(created_at__gte=datetime.now() - timedelta(days=30))

    # Filter by payment method
    if payment_filter in ['gcash', 'paymaya', 'onsite']:
        orders = orders.filter(payment_method=payment_filter)

    # Statistics (from all orders, not filtered)
    all_orders = Order.objects.all()
    pending_orders = all_orders.filter(status='pending').count()
    processing_orders = all_orders.filter(status='processing').count()
    processed_orders = all_orders.filter(status='processed').count()
    cancelled_orders = all_orders.filter(status='cancelled').count()

    # Total revenue (from all completed orders)
    total_revenue = OrderItem.objects.filter(
        order__status__in=['processed', 'processing']
    ).aggregate(
        total=Sum(F('unit_price') * F('quantity'))
    )['total'] or 0

    # Pagination
    paginator = Paginator(orders, 15)  # 15 orders per page
    page_number = request.GET.get('page', 1)
    orders_page = paginator.get_page(page_number)

    context = {
        'orders': orders_page,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'processed_orders': processed_orders,
        'cancelled_orders': cancelled_orders,
        'total_revenue': total_revenue,
        'total_orders': all_orders.count(),
        'search_query': search_query,
        'status_filter': status_filter,
        'date_filter': date_filter,
        'payment_filter': payment_filter,
        'active_page': 'orders',
    }

    return render(request, 'staff/order.html', context)


@login_required
@staff_required
def update_order_status(request, order_ref):
    """Update order status with logging"""
    if request.method != 'POST':
        return redirect('orders:staff_orders')
    
    order = get_object_or_404(Order, order_ref=order_ref)
    new_status = request.POST.get('status')
    
    if new_status not in dict(Order.Status.choices):
        messages.error(request, 'Invalid status')
        return redirect('orders:staff_orders')
    
    # Prevent processing if payment is not verified
    if new_status in ['processing', 'processed'] and not order.payment_verified:
        messages.error(request, f'Cannot process order {order.order_ref} - Payment must be verified first')
        return redirect('orders:staff_orders')
    
    old_status = order.get_status_display()
    order.status = new_status
    order.save()
    
    # Log the status change
    CatalogLog.objects.create(
        product_name=f'Order {order.order_ref}',
        action='edited',
        staff_user=request.user,
        details=json.dumps({
            'changes': [f'Status: {old_status} → {order.get_status_display()}']
        })
    )
    
    messages.success(request, f'Order {order.order_ref} marked as {order.get_status_display()}')

    # Notify customer about status change
    try:
        if new_status == 'processing':
            create_notification(order.user, 'order_processing', f'Order {order.order_ref} processing', f'Your order {order.order_ref} is now being processed.', order_ref=order.order_ref)
        elif new_status == 'processed':
            create_notification(order.user, 'order_processed', f'Order {order.order_ref} processed', f'Your order {order.order_ref} has been processed and is ready for claim.', order_ref=order.order_ref)
        elif new_status == 'cancelled':
            create_notification(order.user, 'announcement', f'Order {order.order_ref} cancelled', f'Your order {order.order_ref} was cancelled by staff.', order_ref=order.order_ref)
    except Exception:
        pass
    return redirect('orders:staff_orders')


@login_required
@staff_required
def cancel_order(request, order_ref):
    """Cancel an order"""
    if request.method != 'POST':
        return redirect('orders:staff_orders')
    
    order = get_object_or_404(Order, order_ref=order_ref)
    
    if order.status == 'cancelled':
        messages.warning(request, 'Order is already cancelled')
        return redirect('orders:staff_orders')
    
    old_status = order.get_status_display()
    order.status = Order.Status.CANCELLED
    order.save()
    
    # Log cancellation
    CatalogLog.objects.create(
        product_name=f'Order {order.order_ref}',
        action='edited',
        staff_user=request.user,
        details=json.dumps({
            'changes': [f'Status: {old_status} → Cancelled']
        })
    )
    
    messages.success(request, f'Order {order.order_ref} has been cancelled')
    return redirect('orders:staff_orders')


@login_required
@staff_required
def order_details(request, order_ref):
    """Get order details as JSON for modal display"""
    order = get_object_or_404(Order, order_ref=order_ref)
    
    items_data = []
    for item in order.items.select_related('product').all():
        items_data.append({
            'name': item.product.name,
            'quantity': item.quantity,
            'unit_price': float(item.unit_price),
            'line_total': float(item.line_total)
        })
    
    data = {
        'order_ref': order.order_ref,
        'claim_token': order.claim_token,
        'is_claimed': order.is_claimed,
        'claimed_at': order.claimed_at.strftime('%B %d, %Y, %I:%M %p') if order.claimed_at else None,
        'claimed_by': order.claimed_by.email if order.claimed_by else None,
        'status': order.get_status_display(),
        'status_value': order.status,
        'payment_method': order.get_payment_method_display(),
        'payment_method_value': order.payment_method,
        'transaction_id': order.transaction_id or 'N/A',
        'created_at': order.created_at.strftime('%B %d, %Y, %I:%M %p'),
        'total_amount': float(order.total_amount),
        'customer_name': f'{order.user.first_name} {order.user.last_name}',
        'customer_email': order.user.email,
        'items': items_data,
        'payment_verified': order.payment_verified,
        'payment_receipt_url': order.payment_receipt.url if order.payment_receipt else None,
        'verified_by': order.verified_by.email if order.verified_by else None,
    }
    
    return JsonResponse(data)


@login_required
@staff_required
def staff_claim(request):
    """Staff claim verification using claim token"""
    order = None
    total_amount = 0
    error_message = None

    # Get POST inputs if submitted
    claim_token_input = request.POST.get('claim_token', '').strip().upper() if request.method == 'POST' else ''

    if request.method == 'POST':
        if not claim_token_input:
            error_message = "Please enter a Claim Token."
        else:
            try:
                # Lookup order by claim_token
                order = Order.objects.get(claim_token=claim_token_input, status='processed')

                # Check if already claimed
                if order.is_claimed:
                    error_message = "This order has already been claimed."
                    order = None
                else:
                    # Calculate total dynamically
                    total_amount = order.items.aggregate(
                        total=Sum(
                            ExpressionWrapper(F('unit_price') * F('quantity'), output_field=DecimalField())
                        )
                    )['total'] or 0

            except Order.DoesNotExist:
                error_message = "Invalid Claim Token or order not ready for claiming."

    # Recent claimed orders (last 5 accepted claims)
    recent_claims = Order.objects.filter(is_claimed=True).order_by('-claimed_at')[:5]

    context = {
        'order': order,
        'total_amount': total_amount,
        'error_message': error_message,
        'recent_claims': recent_claims,
        'claim_token': claim_token_input,
        'active_page': 'claim',
    }

    return render(request, 'staff/claim.html', context)


@login_required
@staff_required
def accept_claim(request, order_ref):
    from django.utils import timezone
    from django.db import transaction
    
    order = get_object_or_404(Order, order_ref=order_ref)
    
    # Use transaction to ensure atomicity
    with transaction.atomic():
        # Deduct stock for each item in the order
        stock_changes = []
        for item in order.items.select_for_update().all():
            product = item.product
            
            # Check if enough stock is available
            if product.stock < item.quantity:
                messages.error(
                    request, 
                    f"Insufficient stock for {product.name}. Available: {product.stock}, Required: {item.quantity}"
                )
                return redirect('orders:staff_claim')
            
            # Deduct stock
            old_stock = product.stock
            product.stock -= item.quantity
            product.save(update_fields=['stock'])
            
            stock_changes.append({
                'product': product.name,
                'quantity_claimed': item.quantity,
                'old_stock': old_stock,
                'new_stock': product.stock
            })
            
            # Log stock change for each product
            CatalogLog.objects.create(
                product_name=product.name,
                action='edited',
                staff_user=request.user,
                details=json.dumps({
                    'changes': [f'Stock reduced by {item.quantity} (claimed from Order {order.order_ref}). Stock: {old_stock} → {product.stock}']
                })
            )
        
        # Mark order as claimed
        order.is_claimed = True
        order.claimed_at = timezone.now()
        order.claimed_by = request.user
        order.save()
        
        # Log claim action
        CatalogLog.objects.create(
            product_name=f'Order {order.order_ref}',
            action='edited',
            staff_user=request.user,
            details=json.dumps({
                'changes': [f'Order claimed by {request.user.email} using token {order.claim_token}'],
                'stock_deductions': stock_changes
            })
        )
    
    messages.success(request, f"Order {order.order_ref} has been successfully claimed and stock has been deducted.")
    try:
        create_notification(order.user, 'order_claimed', f'Order {order.order_ref} claimed', f'Your order {order.order_ref} has been claimed by staff.', order_ref=order.order_ref)
    except Exception:
        pass
    return redirect('orders:staff_claim')


@login_required
@staff_required
def reject_claim(request, order_ref):
    order = get_object_or_404(Order, order_ref=order_ref)
    messages.warning(request, f"Order {order.order_ref} claim has been rejected.")
    try:
        create_notification(order.user, 'announcement', f'Order {order.order_ref} claim rejected', f'Your claim for order {order.order_ref} was rejected by staff.', order_ref=order.order_ref)
    except Exception:
        pass
    return redirect('orders:staff_claim')


@login_required
@staff_required
def verify_payment(request, order_ref):
    """Verify payment receipt and approve/reject"""
    if request.method != 'POST':
        return redirect('orders:staff_orders')
    
    order = get_object_or_404(Order, order_ref=order_ref)
    action = request.POST.get('action')  # 'approve' or 'reject'
    
    if action == 'approve':
        order.payment_verified = True
        order.verified_by = request.user
        order.status = Order.Status.PROCESSING
        order.save()
        
        # Log payment verification
        CatalogLog.objects.create(
            product_name=f'Order {order.order_ref}',
            action='edited',
            staff_user=request.user,
            details=json.dumps({
                'changes': [f'Payment verified and approved by {request.user.email}']
            })
        )
        
        messages.success(request, f'Payment for order {order.order_ref} has been verified and approved')
        try:
            create_notification(order.user, 'payment_verified', f'Payment verified for {order.order_ref}', f'Your payment for order {order.order_ref} was verified by staff.', order_ref=order.order_ref)
        except Exception:
            pass
    
    elif action == 'reject':
        order.payment_verified = False
        order.status = Order.Status.CANCELLED
        order.save()
        
        # Log payment rejection
        CatalogLog.objects.create(
            product_name=f'Order {order.order_ref}',
            action='edited',
            staff_user=request.user,
            details=json.dumps({
                'changes': [f'Payment rejected by {request.user.email}']
            })
        )
        
        messages.warning(request, f'Payment for order {order.order_ref} has been rejected')
        try:
            create_notification(order.user, 'payment_rejected', f'Payment rejected for {order.order_ref}', f'Your payment for order {order.order_ref} was rejected by staff.', order_ref=order.order_ref)
        except Exception:
            pass
    
    return redirect('orders:staff_orders')


@login_required
@staff_required
def export_orders_csv(request):
    """Export orders to CSV"""
    import csv
    from django.http import HttpResponse
    
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'all')
    date_filter = request.GET.get('date', 'all')
    payment_filter = request.GET.get('payment', 'all')
    
    # Get orders queryset
    orders = Order.objects.select_related('user').prefetch_related('items').all()
    
    # Apply filters
    if search_query:
        orders = orders.filter(
            Q(order_ref__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(transaction_id__icontains=search_query)
        )
    
    if status_filter != 'all':
        orders = orders.filter(status=status_filter)
    
    if date_filter == 'today':
        orders = orders.filter(created_at__date=datetime.now().date())
    elif date_filter == 'week':
        orders = orders.filter(created_at__gte=datetime.now() - timedelta(days=7))
    elif date_filter == 'month':
        orders = orders.filter(created_at__gte=datetime.now() - timedelta(days=30))
    
    if payment_filter != 'all':
        orders = orders.filter(payment_method=payment_filter)
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="orders_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Order ID',
        'Customer Name',
        'Email',
        'Date',
        'Items Count',
        'Total Amount',
        'Payment Method',
        'Payment Verified',
        'Status',
        'Claimed'
    ])
    
    for order in orders.order_by('-created_at'):
        total = sum(item.unit_price * item.quantity for item in order.items.all())
        writer.writerow([
            order.order_ref,
            f"{order.user.first_name} {order.user.last_name}".strip() or order.user.username,
            order.user.email,
            order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            order.items.count(),
            f"₱{total:.2f}",
            order.get_payment_method_display(),
            'Yes' if order.payment_verified else 'No',
            order.get_status_display(),
            'Yes' if order.is_claimed else 'No'
        ])
    
    return response
