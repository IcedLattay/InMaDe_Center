from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.html import escape
from django.core.exceptions import ValidationError
import re
from .models import Profile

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
    return redirect('accounts:login')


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
            return render(request, "accounts/register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'username': username,
                'email': email,
            })
        
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, "accounts/register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'username': username,
                'email': email,
            })
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, "accounts/register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
            })
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email address is already registered")
            return render(request, "accounts/register-student.html", {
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
            return redirect("accounts:login")
            
        except Exception as e:
            messages.error(request, "An error occurred during registration. Please try again.")
            return render(request, "accounts/register-student.html", {
                'first_name': first_name,
                'last_name': last_name,
                'username': username,
                'email': email,
            })
    
    return render(request, "accounts/register-student.html")


def forgot_password_page(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username", "").strip()
        username_or_email = sanitize_input(username_or_email)
        
        try:
            validate_username_or_email(username_or_email)
        except ValidationError as e:
            messages.error(request, str(e))
            return render(request, "accounts/forgot-password.html", {
                'username_value': username_or_email
            })
        
        try:
            if re.match(r'^\d{2}-\d{4}-\d{3}$', username_or_email):
                user = User.objects.filter(username=username_or_email).first()
            else:
                user = User.objects.filter(email=username_or_email).first()
            
            if user:
                messages.success(
                    request, 
                    f"If an account with {username_or_email} exists, a password reset email has been sent."
                )
            else:
                messages.success(
                    request, 
                    f"If an account with {username_or_email} exists, a password reset email has been sent."
                )
            
            return render(request, "accounts/forgot-password.html")
            
        except Exception as e:
            print(f"Error in password reset for {username_or_email}: {str(e)}")
            messages.error(
                request, 
                "An error occurred while processing your request. Please try again."
            )
            return render(request, "accounts/forgot-password.html", {
                'username_value': username_or_email
            })
    
    return render(request, "accounts/forgot-password.html")

def admin_login(request):
    """Admin login view with improved validation and security"""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        
        # Validate inputs
        error_message = None
        
        if not username:
            error_message = "Username is required"
        elif not password:
            error_message = "Password is required"
        elif len(password) < 8:
            error_message = "Invalid credentials"
        
        if error_message:
            return render(request, "staff/admin_login.html", {
                "error": error_message
            })
        
        try:
            # Authenticate user
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                # Check if user is staff
                if user.is_staff and user.is_active:
                    login(request, user)
                    return redirect("main:admin_dashboard")
                else:
                    error_message = "This account does not have admin privileges"
            else:
                error_message = "Invalid username or password"
                
        except Exception as e:
            print(f"Admin login error: {str(e)}")
            error_message = "An error occurred during login. Please try again."
        
        return render(request, "staff/admin_login.html", {
            "error": error_message,
            "username": username  # Preserve username for UX
        })

    return render(request, "staff/admin_login.html")


@login_required
def profile_view(request):
    """User profile view with improved validation"""
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    # Get or create cart for badge display
    from cart.models import Cart
    cart, cart_created = Cart.objects.get_or_create(
        user=request.user,
        is_active=True,
        defaults={'is_active': True}
    )
    
    if request.method == 'POST':
        try:
            # Check which form was submitted
            if 'change_password' in request.POST:
                # Password change form
                current_password = request.POST.get('current_password', '').strip()
                new_password = request.POST.get('new_password', '').strip()
                confirm_password = request.POST.get('confirm_password', '').strip()

                # Validate inputs
                if not current_password:
                    messages.error(request, "Current password is required.")
                elif not new_password:
                    messages.error(request, "New password is required.")
                elif not confirm_password:
                    messages.error(request, "Password confirmation is required.")
                elif not request.user.check_password(current_password):
                    messages.error(request, "Current password is incorrect.")
                elif new_password != confirm_password:
                    messages.error(request, "New passwords do not match.")
                elif current_password == new_password:
                    messages.error(request, "New password must be different from current password.")
                else:
                    try:
                        validate_password(new_password)
                    except ValidationError as e:
                        messages.error(request, str(e))
                    else:
                        request.user.set_password(new_password)
                        request.user.save()
                        messages.success(request, "Password updated successfully!")
            else:
                # Profile update form
                first_name = request.POST.get('first_name', '').strip()
                last_name = request.POST.get('last_name', '').strip()
                email = request.POST.get('email', '').strip()
                
                # Sanitize inputs
                first_name = sanitize_input(first_name)
                last_name = sanitize_input(last_name)
                email = sanitize_input(email)
                
                # Validate inputs
                try:
                    validate_name(first_name, "First name")
                    validate_name(last_name, "Last name")
                    validate_email(email)
                except ValidationError as e:
                    messages.error(request, str(e))
                else:
                    # Check if email is already in use by another user
                    if User.objects.filter(email=email).exclude(pk=request.user.pk).exists():
                        messages.error(request, "This email is already in use by another account.")
                    else:
                        # Update user info
                        request.user.first_name = first_name
                        request.user.last_name = last_name
                        request.user.email = email
                        request.user.save()
                        
                        messages.success(request, 'Profile updated successfully!')
        except Exception as e:
            messages.error(request, f"An unexpected error occurred: {str(e)}")
        
        return redirect('accounts:profile')

    context = {
        'user': request.user,
        'profile': profile,
        'cart': cart,
    }
    return render(request, 'student/profile.html', context)



def admin_dashboard(request):
    return render(request, "staff/dashboard.html")
    