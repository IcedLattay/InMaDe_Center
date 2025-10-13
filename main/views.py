from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse

import re
from django.utils.html import escape
from django.core.exceptions import ValidationError

def sanitize_input(value):
    if value is None:
        return ""
    value = str(value).strip()
    value = escape(value)
    return value

def validate_username_or_email(value):
    if not value:
        raise ValidationError("Username/email is required")
    
    if len(value) < 3:
        raise ValidationError("Username/email must be at least 3 characters long")
    
    if len(value) > 150:
        raise ValidationError("Username/email is too long")
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_pattern, value):
        if re.search(r'[<>"\'\\]', value):
            raise ValidationError("Username contains invalid characters")
    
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
            return render(request, "login-student.html", {
                'username_value': username_or_email
            })
        
        if not password:
            messages.error(request, "Password is required")
            return render(request, "login-student.html", {
                'username_value': username_or_email
            })
        
        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters long")
            return render(request, "login-student.html", {
                'username_value': username_or_email
            })
        
        user = authenticate(request, username=username_or_email, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                return redirect("home")
            else:
                messages.error(request, "Your account is disabled")
        else:
            messages.error(request, "Invalid username/email or password")

    return render(request, "login-student.html")

def logout_user(request):
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('login')

def home_page(request):
    if not request.user.is_authenticated:
        return redirect("login")
    return render(request, "home.html")

def register_page(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        user.save()

        messages.success(request, "Account created successfully! Please log in.")
        return redirect("login")

    return render(request, "register-student.html")

def forgot_password_page(request):
    return render(request, "forgot-password.html")

def hello_page(request):
    return HttpResponse("Hello, this is a test page!")