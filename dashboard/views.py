from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


@login_required
def student_dashboard(request):
    """Student dashboard view"""
    if request.user.is_staff:
        return redirect('dashboard:staff_dashboard')
    return render(request, 'student/dashboard.html', {
        'user': request.user
    })


@login_required
def staff_dashboard(request):
    """Staff dashboard view"""
    if not request.user.is_staff:
        return redirect('dashboard:student_dashboard')
    return render(request, 'staff/dashboard.html', {
        'user': request.user
    })
