from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import HttpResponse

def login_page(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username_or_email, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Invalid username/email or password")

    return render(request, "login-student.html")

def logout_user(request):
    logout(request)
    return redirect("login")

def home_page(request):
    if not request.user.is_authenticated:
        return redirect("login")
    return render(request, "home.html")

def register_page(request):
    return render(request, "register-student.html")

def forgot_password_page(request):
    return render(request, "forgot-password.html")

def hello_page(request):
    return HttpResponse("Hello, this is a test page!")