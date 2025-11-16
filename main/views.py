from decimal import Decimal
import re
import secrets
import string

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.utils.html import escape
from django.db.models import Sum, Q

from orders.models import Order

User = get_user_model()



def sanitize_input(value):
    if value is None:
        return ""
    value = str(value).strip()
    value = escape(value)
    return value

def validate_username_or_email(value):
    if not value:
        raise ValidationError("Username/email is required")
    
    username_pattern = r'^\d{2}-\d{4}-\d{3}$'
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(username_pattern, value) and not re.match(email_pattern, value):
        raise ValidationError("Invalid username/email format. Username must be XX-XXXX-XXX or a valid email")
    
    return value

def login_page(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        
        username_or_email = sanitize_input(username_or_email)
        
        try:
            validate_username_or_email(username_or_email)
        except ValidationError as e:
            messages.error(request, str(e))
            return render(request, "accounts/login-student.html", {
                'username_value': username_or_email
            })
        
        if not password:
            messages.error(request, "Password is required")
            return render(request, "accounts/login-student.html", {
                'username_value': username_or_email
            })
        
        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters long")
            return render(request, "accounts/login-student.html", {
                'username_value': username_or_email
            })
        
        user = authenticate(request, username=username_or_email, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                # Redirect directly to appropriate dashboard based on user type
                if user.is_staff:
                    return redirect("dashboard:staff_dashboard")
                else:
                    return redirect("dashboard:student_dashboard")
            else:
                messages.error(request, "Your account is disabled")
        else:
            messages.error(request, "Invalid username/email or password")

    return render(request, "accounts/login-student.html")

def logout_user(request):
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('main:login')

def home_page(request):
    if not request.user.is_authenticated:
        return redirect("main:login")
    # Redirect to appropriate dashboard based on user type
    if request.user.is_staff:
        return redirect("dashboard:staff_dashboard")
    else:
        return redirect("dashboard:student_dashboard")


def validate_email(email):
    if not email:
        raise ValidationError("Email is required")
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        raise ValidationError("Please enter a valid email address")
    
    return email

def validate_username(username):
    if not username:
        raise ValidationError("Username is required")
    
    username_pattern = r'^\d{2}-\d{4}-\d{3}$'
    
    if not re.match(username_pattern, username):
        raise ValidationError("Username must be in the format: XX-XXXX-XXX (numbers only)")
    
    return username

def validate_name(name, field_name):
    if not name:
        raise ValidationError(f"{field_name} is required")
    
    if len(name) < 2:
        raise ValidationError(f"{field_name} must be at least 2 characters long")
    
    if len(name) > 30:
        raise ValidationError(f"{field_name} is too long (max 30 characters)")
    
    name_pattern = r'^[a-zA-Z\s\-\']+$'
    if not re.match(name_pattern, name):
        raise ValidationError(f"{field_name} can only contain letters, spaces, hyphens, and apostrophes")
    
    return name

def validate_password(password):
    if not password:
        raise ValidationError("Password is required")
    
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long")
    
    if len(password) > 128:
        raise ValidationError("Password is too long")
    
    if not re.search(r'[A-Z]', password):
        raise ValidationError("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        raise ValidationError("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        raise ValidationError("Password must contain at least one number")
    
    return password

def register_page(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")
        
        first_name = sanitize_input(first_name)
        last_name = sanitize_input(last_name)
        username = sanitize_input(username)
        email = sanitize_input(email)
        
        try:
            validate_name(first_name, "First name")
            validate_name(last_name, "Last name")
            validate_username(username)
            validate_email(email)
            validate_password(password)
        except ValidationError as e:
            messages.error(request, str(e))
            return render(request, "register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'username': username,
                'email': email,
            })
        
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, "register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'username': username,
                'email': email,
            })
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, "register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
            })
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email address is already registered")
            return render(request, "register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'username': username,
            })
        
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            messages.success(request, "Account created successfully! Please log in.")
            return redirect("main:login")
            
        except Exception as e:
            messages.error(request, "An error occurred during registration. Please try again.")
            return render(request, "register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'username': username,
                'email': email,
            })
    
    return render(request, "register-student.html")

def hello_page(request):
    return HttpResponse("Hello, this is a test page!")


def sanitize_input(value):
    """
    Basic input sanitization to prevent XSS attacks
    """
    if value is None:
        return ""
    value = str(value).strip()
    value = escape(value)
    return value

def validate_username_or_email(value):
    """
    Validate username/email format for password recovery
    """
    if not value:
        raise ValidationError("Username/email is required")
    
    username_pattern = r'^\d{2}-\d{4}-\d{3}$'
    
    # Basic email validation pattern
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    # Check if it matches either username format or email format
    if not re.match(username_pattern, value) and not re.match(email_pattern, value):
        raise ValidationError("Invalid username/email format. Username must be XX-XXXX-XXX or a valid email")
    
    return value

def generate_reset_token(length=32):
    """Generate a secure random token for password reset"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def forgot_password_page(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username", "").strip()
        
        # Sanitize input
        username_or_email = sanitize_input(username_or_email)
        
        # Validate input
        try:
            validate_username_or_email(username_or_email)
        except ValidationError as e:
            messages.error(request, str(e))
            return render(request, "forgot-password.html", {
                'username_value': username_or_email
            })
        
        try:
            if re.match(r'^\d{2}-\d{4}-\d{3}$', username_or_email):
                user = User.objects.filter(username=username_or_email).first()
            else:
                user = User.objects.filter(email=username_or_email).first()
            
            if user:
                reset_token = generate_reset_token()
                
                # In a real implementation, you would:
                # 1. Create a PasswordResetToken model or use Django's built-in
                # 2. Store the token with expiration time
                # 3. Send email with reset link
                
                messages.success(
                    request, 
                    f"If an account with {username_or_email} exists, a password reset email has been sent."
                )
                
                print(f"Password reset requested for: {username_or_email}, User found: {user is not None}")
                
            else:
                messages.success(
                    request, 
                    f"If an account with {username_or_email} exists, a password reset email has been sent."
                )
            
            return render(request, "forgot-password.html")
            
        except Exception as e:
            print(f"Error in password reset for {username_or_email}: {str(e)}")
            messages.error(
                request, 
                "An error occurred while processing your request. Please try again."
            )
            return render(request, "forgot-password.html", {
                'username_value': username_or_email
            })
    
    return render(request, "forgot-password.html")



def validate_username_or_email(value):
    if not value:
        raise ValidationError("Username/email is required")
    
    username_pattern = r'^\d{2}-\d{4}-\d{3}$'
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(username_pattern, value) and not re.match(email_pattern, value):
        raise ValidationError("Invalid username/email format. Username must be XX-XXXX-XXX or a valid email")
    
    return value

def generate_reset_token(length=32):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def forgot_password_page(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username", "").strip()
        
        username_or_email = sanitize_input(username_or_email)
        
        try:
            validate_username_or_email(username_or_email)
        except ValidationError as e:
            messages.error(request, str(e))
            return render(request, "forgot-password.html", {
                'username_value': username_or_email
            })
        
        try:
            if re.match(r'^\d{2}-\d{4}-\d{3}$', username_or_email):
                user = User.objects.filter(username=username_or_email).first()
            else:
                user = User.objects.filter(email=username_or_email).first()
            
            if user:
                reset_token = generate_reset_token()
                
                debug_message = f"Password reset token for {user.username}: {reset_token}"
                messages.success(request, debug_message)
                print(f"DEBUG - {debug_message}")
                
            else:
                messages.success(
                    request, 
                    f"If an account with {username_or_email} exists, a password reset email has been sent."
                )
            
            return render(request, "forgot-password.html")
            
        except Exception as e:
            print(f"Error in password reset for {username_or_email}: {str(e)}")
            messages.error(
                request, 
                "An error occurred while processing your request. Please try again."
            )
            return render(request, "forgot-password.html", {
                'username_value': username_or_email
            })
    
    return render(request, "forgot-password.html")

def admin_dashboard(request):
    return render(request, "staff/dashboard.html")

@login_required
def staff_orders(request):
    if not request.user.is_staff:
        return redirect('main:login')

    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'all').lower()

    orders = Order.objects.all().order_by('-created_at')

    if search_query:
        # Filter by order ID (use order_number property)
        orders = [o for o in orders if search_query in o.order_number]

    if status_filter in ['pending', 'processed', 'claimed']:
        orders = orders.filter(status=status_filter)

    # KPIs
    pending_orders = Order.objects.filter(status='pending').count()
    processed_orders = Order.objects.filter(status='processed').count()
    claimed_orders = Order.objects.filter(status='claimed').count()
    total_revenue = sum([o.total_amount for o in Order.objects.filter(status='processed')], Decimal('0.00'))

    context = {
        'orders': orders,
        'search_query': search_query,
        'status_filter': status_filter,
        'pending_orders': pending_orders,
        'processed_orders': processed_orders,
        'claimed_orders': claimed_orders,
        'total_revenue': total_revenue,
    }
    return render(request, 'staff/order_management.html', context)

@login_required
def update_order_status(request, order_id):
    if not request.user.is_staff:
        return redirect('main:login')

    order = get_object_or_404(Order, id=order_id)

    # Status workflow: pending -> processed -> claimed
    if order.status == 'pending':
        order.status = 'processed'
    elif order.status == 'processed':
        order.status = 'claimed'

    order.save()
    return redirect('main:staff_orders')