from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from catalog.models import Product, Category, Department, CatalogLog
from django.db.models import Q
from accounts.decorators import staff_required
import json


@staff_required
def product_management(request):
    """Product management page"""
    products = Product.objects.all().select_related('category', 'department')
    categories = Category.objects.all()
    departments = Department.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
        'departments': departments,
        'active_page': 'products',
    }
    return render(request, 'staff/product.html', context)


@staff_required
@require_http_methods(["POST"])
def upload_product_image(request, product_id):
    """Upload image for a product"""
    product = get_object_or_404(Product, id=product_id)
    
    if 'image' not in request.FILES:
        return JsonResponse({'success': False, 'error': 'No image file provided'}, status=400)
    
    image_file = request.FILES['image']
    product.image = image_file
    product.save()
    
    return JsonResponse({
        'success': True,
        'message': 'Image uploaded successfully',
        'image_url': product.image.url if product.image else ''
    })


@staff_required
@require_http_methods(["POST"])
def create_product(request):
    """Create a new product"""
    name = request.POST.get('name', '').strip()
    description = request.POST.get('description', '').strip()
    price = request.POST.get('price', 0)
    stock = request.POST.get('stock', 0)
    category_id = request.POST.get('category_id')
    department_id = request.POST.get('department_id')
    
    if not all([name, price, category_id, department_id]):
        return JsonResponse({'success': False, 'error': 'Missing required fields'}, status=400)
    
    try:
        category = Category.objects.get(id=category_id)
        department = Department.objects.get(id=department_id)
        
        product = Product.objects.create(
            name=name,
            description=description,
            price=float(price),
            stock=int(stock),
            category=category,
            department=department,
            is_active=True
        )
        
        # Handle image upload
        if 'image' in request.FILES:
            product.image = request.FILES['image']
            product.save()
        
        # Log the activity
        details = json.dumps({
            'price': str(price),
            'stock': int(stock),
            'category': category.name,
            'department': department.name,
        })
        CatalogLog.objects.create(
            product_name=name,
            action='added',
            staff_user=request.user,
            product=product,
            details=details
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Product created successfully',
            'product_id': product.id
        })
    except (Category.DoesNotExist, Department.DoesNotExist) as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@staff_required
@require_http_methods(["POST"])
def update_product(request, product_id):
    """Update product details"""
    product = get_object_or_404(Product, id=product_id)
    
    # Store old values for logging
    old_values = {
        'name': product.name,
        'price': str(product.price),
        'stock': product.stock,
        'category': product.category.name,
        'department': product.department.name,
    }
    
    name = request.POST.get('name', product.name).strip()
    description = request.POST.get('description', product.description).strip()
    price = request.POST.get('price', product.price)
    stock = request.POST.get('stock', product.stock)
    category_id = request.POST.get('category_id', product.category.id)
    department_id = request.POST.get('department_id', product.department.id)
    
    try:
        product.name = name
        product.description = description
        product.price = float(price)
        product.stock = int(stock)
        product.category = Category.objects.get(id=category_id)
        product.department = Department.objects.get(id=department_id)
        
        # Handle image upload
        if 'image' in request.FILES:
            product.image = request.FILES['image']
        
        product.save()
        
        # Log the activity
        changes = []
        if old_values['name'] != name:
            changes.append(f"Name: {old_values['name']} → {name}")
        if old_values['price'] != str(price):
            changes.append(f"Price: ₱{old_values['price']} → ₱{price}")
        if old_values['stock'] != int(stock):
            changes.append(f"Stock: {old_values['stock']} → {stock}")
        
        details = json.dumps({
            'changes': changes,
            'new_values': {
                'price': str(price),
                'stock': int(stock),
                'category': product.category.name,
                'department': product.department.name,
            }
        })
        
        CatalogLog.objects.create(
            product_name=name,
            action='edited',
            staff_user=request.user,
            product=product,
            details=details
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Product updated successfully'
        })
    except (Category.DoesNotExist, Department.DoesNotExist) as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@staff_required
@require_http_methods(["POST"])
def delete_product(request, product_id):
    """Delete a product"""
    product = get_object_or_404(Product, id=product_id)
    
    # Store product info for logging
    product_name = product.name
    product_details = json.dumps({
        'price': str(product.price),
        'stock': product.stock,
        'category': product.category.name,
        'department': product.department.name,
    })
    
    # Log the activity before deletion
    CatalogLog.objects.create(
        product_name=product_name,
        action='deleted',
        staff_user=request.user,
        product=None,  # Product will be deleted
        details=product_details
    )
    
    product.delete()
    
    return JsonResponse({
        'success': True,
        'message': 'Product deleted successfully'
    })
