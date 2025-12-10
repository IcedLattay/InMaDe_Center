from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils.text import slugify
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse
from .models import Product, Category, Department
from accounts.decorators import staff_required


def _ensure_default_products():
    """Ensure default sample products exist in the database"""
    # Create or get Engineering department
    eng_dept, _ = Department.objects.get_or_create(
        name='Engineering',
        defaults={'slug': slugify('Engineering')}
    )
    
    # Create or get Medical department
    med_dept, _ = Department.objects.get_or_create(
        name='Medical',
        defaults={'slug': slugify('Medical')}
    )
    
    # Create or get Science department
    sci_dept, _ = Department.objects.get_or_create(
        name='Science',
        defaults={'slug': slugify('Science')}
    )
    
    # Create or get Notebooks category
    notebooks_cat, _ = Category.objects.get_or_create(
        name='Notebooks',
        defaults={'slug': slugify('Notebooks')}
    )
    
    # Create or get Engineering Notebook
    Product.objects.get_or_create(
        name='Engineering Notebook',
        defaults={
            'description': 'Standard engineering notebook with grid pages',
            'price': 85.00,
            'stock': 50,
            'is_active': True,
            'category': notebooks_cat,
            'department': eng_dept
        }
    )
    
    # Create or get Lab Work Notebook - Medical
    Product.objects.get_or_create(
        name='Lab Work Notebook - Medical',
        defaults={
            'description': 'Medical department lab notebook',
            'price': 95.00,
            'stock': 30,
            'is_active': True,
            'category': notebooks_cat,
            'department': med_dept
        }
    )
    
    # Create or get Lab Work Notebook - Chemistry
    Product.objects.get_or_create(
        name='Lab Work Notebook - Chemistry',
        defaults={
            'description': 'Chemistry lab notebook with safety guidelines',
            'price': 90.00,
            'stock': 25,
            'is_active': True,
            'category': notebooks_cat,
            'department': sci_dept
        }
    )
    
# Logs view for catalog
from django.http import HttpResponse
from django.db.models import Count
from .models import CatalogLog
from django.core.paginator import Paginator
import json

@staff_required
def logs(request):
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    action_filter = request.GET.get('action', 'all').lower()
    category_filter = request.GET.get('category', '').strip()
    department_filter = request.GET.get('department', '').strip()
    
    # Get all logs ordered by creation date
    logs_qs = CatalogLog.objects.select_related('staff_user', 'product').order_by('-created_at')
    
    # Apply search filter
    if search_query:
        logs_qs = logs_qs.filter(
            Q(product_name__icontains=search_query) |
            Q(staff_user__username__icontains=search_query)
        )
    
    # Apply action filter
    if action_filter in ['added', 'edited', 'deleted']:
        logs_qs = logs_qs.filter(action=action_filter)
    
    # Apply category filter
    if category_filter:
        logs_qs = logs_qs.filter(product__category__slug=category_filter)
    
    # Apply department filter
    if department_filter:
        logs_qs = logs_qs.filter(product__department__slug=department_filter)
    
    # Calculate KPIs
    total_logs = CatalogLog.objects.count()
    added_count = CatalogLog.objects.filter(action='added').count()
    edited_count = CatalogLog.objects.filter(action='edited').count()
    deleted_count = CatalogLog.objects.filter(action='deleted').count()
    
    # Pagination
    paginator = Paginator(logs_qs, 20)  # 20 logs per page
    page = request.GET.get('page', 1)
    logs_page = paginator.get_page(page)
    
    # Parse JSON details for better template display
    for log in logs_page:
        if log.details:
            try:
                parsed = json.loads(log.details)
                if log.action == 'edited' and 'changes' in parsed:
                    log.formatted_details = '\n'.join(parsed['changes'])
                else:
                    # Format as key-value pairs
                    formatted = []
                    for key, value in parsed.items():
                        if key != 'changes':
                            formatted.append(f"{key.replace('_', ' ').title()}: {value}")
                    log.formatted_details = '\n'.join(formatted)
            except (json.JSONDecodeError, AttributeError):
                log.formatted_details = log.details
        else:
            log.formatted_details = ''
    
    context = {
        'logs': logs_page,
        'total_logs': total_logs,
        'added_count': added_count,
        'edited_count': edited_count,
        'deleted_count': deleted_count,
        'search_query': search_query,
        'action_filter': action_filter,
        'category_filter': category_filter,
        'department_filter': department_filter,
        'categories': Category.objects.all(),
        'departments': Department.objects.all(),
        'active_page': 'catalog_logs',
    }
    
    return render(request, 'staff/catalog_logs.html', context)


@login_required
def catalog_view(request):
    """Materials catalog view"""
    # Ensure default products exist
    _ensure_default_products()
    
    products = Product.objects.filter(is_active=True).select_related('category', 'department')
    categories = Category.objects.all()
    departments = Department.objects.all()
    
    # Filter by category if provided
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Filter by department if provided
    department_slug = request.GET.get('department')
    if department_slug:
        products = products.filter(department__slug=department_slug)
    
    # Search functionality - search in name and description
    search_query = request.GET.get('search')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(products, 12)  # 12 products per page
    page = request.GET.get('page', 1)
    
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)
    
    # Get or create cart for badge display
    from cart.models import Cart
    cart, created = Cart.objects.get_or_create(
        user=request.user,
        is_active=True,
        defaults={'is_active': True}
    )
    
    context = {
        'products': products,
        'categories': categories,
        'departments': departments,
        'user': request.user,
        'cart': cart,
        'paginator': paginator,
    }
    return render(request, 'student/catalog.html', context)


@login_required
def catalog_products_partial(request):
    """AJAX endpoint for loading product grid with pagination"""
    products = Product.objects.filter(is_active=True).select_related('category', 'department')
    
    # Filter by category if provided
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Filter by department if provided
    department_slug = request.GET.get('department')
    if department_slug:
        products = products.filter(department__slug=department_slug)
    
    # Search functionality - search in name and description
    search_query = request.GET.get('search', '').strip()
    print(f"DEBUG: search_query = '{search_query}'")  # Debug log
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )
        print(f"DEBUG: After search filter, products count = {products.count()}")  # Debug log
    
    # Pagination
    paginator = Paginator(products, 12)  # 12 products per page
    page = request.GET.get('page', 1)
    
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)
    
    # Get or create cart for badge display
    from cart.models import Cart
    cart, created = Cart.objects.get_or_create(
        user=request.user,
        is_active=True,
        defaults={'is_active': True}
    )
    
    context = {
        'products': products,
        'paginator': paginator,
        'cart': cart,
        'search_query': search_query or '',
        'category_slug': category_slug or '',
        'department_slug': department_slug or '',
    }
    return render(request, 'student/catalog_products.html', context)
