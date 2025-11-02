from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('home/', views.home_page, name='home'),
    path('register/', views.register_page, name='register'),
    path('forgot-password/', views.forgot_password_page, name='forgot_password'),
    path('', views.login_page, name='index'),
]