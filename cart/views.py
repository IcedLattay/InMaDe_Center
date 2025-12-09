from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Cart, CartItem
from catalog.models import Product


@login_required
def cart_view(request):
    """Shopping cart view"""
    cart, created = Cart.objects.get_or_create(
        user=request.user,
        is_active=True,
        defaults={'is_active': True}
    )
    cart_items = cart.items.select_related('product').all()
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'user': request.user,
    }
    return render(request, 'student/cart.html', context)


@login_required
def add_to_cart(request, product_id):
    """Add product to cart with specified quantity"""
    # Check if AJAX/HTMX request
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.headers.get('HX-Request')
    
    product = get_object_or_404(Product, id=product_id, is_active=True)
    
    # Get quantity from POST or default to 1
    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity <= 0:
            quantity = 1
        # Check if quantity exceeds available stock
        if quantity > product.stock:
            if is_ajax:
                return JsonResponse({
                    'success': False,
                    'message': f'Only {product.stock} units available in stock'
                })
            messages.error(request, f'Only {product.stock} units available in stock')
            return redirect('catalog:catalog')
    except (ValueError, TypeError):
        quantity = 1
    
    cart, created = Cart.objects.get_or_create(
        user=request.user,
        is_active=True,
        defaults={'is_active': True}
    )
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        # Update quantity, but check stock availability
        new_quantity = cart_item.quantity + quantity
        if new_quantity > product.stock:
            if is_ajax:
                return JsonResponse({
                    'success': False,
                    'message': f'Cannot add more. Only {product.stock} units available in stock'
                })
            messages.error(request, f'Cannot add more. Only {product.stock} units available in stock')
            # Redirect back to catalog to preserve filters/search
            referer = request.META.get('HTTP_REFERER', '')
            if 'catalog' in referer:
                return redirect(referer)
            return redirect('catalog:catalog')
        cart_item.quantity = new_quantity
        cart_item.save()
        message = f'Updated {product.name} quantity to {cart_item.quantity} in cart'
    else:
        message = f'{product.name} ({quantity}) added to cart successfully!'
    
    # Return JSON response for AJAX requests
    if is_ajax:
        return JsonResponse({
            'success': True,
            'message': message,
            'cart_count': cart.total_items,
            'product_name': product.name,
            'quantity': cart_item.quantity
        })
    
    # Traditional redirect for non-AJAX requests
    messages.success(request, message)
    referer = request.META.get('HTTP_REFERER', '')
    if referer:
        return redirect(referer)
    return redirect('catalog:catalog')


@login_required
def remove_from_cart(request, cart_item_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'{product_name} removed from cart')
    return redirect('cart:cart')


@login_required
def update_cart_item(request, cart_item_id):
    """Update cart item quantity"""
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
    product = cart_item.product
    
    try:
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity <= 0:
            cart_item.delete()
            messages.success(request, f'{product.name} removed from cart')
        else:
            # Check stock availability
            if quantity > product.stock:
                messages.error(request, f'Only {product.stock} units available in stock for {product.name}')
                return redirect('cart:cart')
            
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, f'{product.name} quantity updated to {quantity}')
    except (ValueError, TypeError):
        messages.error(request, 'Invalid quantity')
    
    return redirect('cart:cart')
