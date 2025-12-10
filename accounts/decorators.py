from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect
from functools import wraps


def staff_required(view_func):
    """
    Decorator for views that checks if the user is staff.
    Redirects to student dashboard if not staff.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())
        
        if not request.user.is_staff:
            return redirect('dashboard:student_dashboard')
        
        return view_func(request, *args, **kwargs)
    
    return _wrapped_view
