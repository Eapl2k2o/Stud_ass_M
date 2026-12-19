from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .decorators import role_required


@login_required
def dashboard_redirect(request):
    """Send each user to the dashboard for their role."""
    target = {
        'admin': 'admin_dashboard',
        'trainer': 'trainer_dashboard',
        'student': 'student_dashboard',
    }.get(request.user.role, 'login')
    return redirect(target)


# @role_required('admin')
# def admin_dashboard(request):
#     return render(request, 'accounts/dashboard.html', {'title': 'Admin Dashboard'})


@role_required('trainer')
def trainer_dashboard(request):
    return render(request, 'accounts/dashboard.html', {'title': 'Trainer Dashboard'})


@role_required('student')
def student_dashboard(request):
    return render(request, 'accounts/dashboard.html', {'title': 'Student Dashboard'})