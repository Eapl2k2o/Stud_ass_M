from django.contrib import messages
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from assessments.models import Submission
from courses.models import Course
from .decorators import role_required
from .forms import PersonForm
from .models import User

ROLES = {'student': 'Student', 'trainer': 'Trainer'}


def _check_role(role):
    if role not in ROLES:
        raise Http404


@role_required('admin')
def admin_dashboard(request):
    context = {
        'title': 'Admin Dashboard',
        'student_count': User.objects.filter(role='student').count(),
        'trainer_count': User.objects.filter(role='trainer').count(),
        'course_count': Course.objects.count(),
        'submission_count': Submission.objects.count(),
        'pending_count': Submission.objects.filter(status='submitted').count(),
    }
    return render(request, 'accounts/admin_dashboard.html', context)


@role_required('admin')
def user_list(request, role):
    _check_role(role)
    q = request.GET.get('q', '').strip()
    users = User.objects.filter(role=role).order_by('first_name', 'username')
    if q:
        users = users.filter(
            Q(username__icontains=q) | Q(first_name__icontains=q) |
            Q(last_name__icontains=q) | Q(email__icontains=q))
    return render(request, 'accounts/user_list.html',
                  {'users': users, 'role': role, 'label': ROLES[role], 'q': q})


@role_required('admin')
def user_add(request, role):
    _check_role(role)
    form = PersonForm(request.POST or None, role=role)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f"{ROLES[role]} added successfully.")
        return redirect('user_list', role=role)
    return render(request, 'accounts/user_form.html',
                  {'form': form, 'role': role, 'label': ROLES[role], 'mode': 'Add'})


@role_required('admin')
def user_edit(request, role, pk):
    _check_role(role)
    user = get_object_or_404(User, pk=pk, role=role)
    form = PersonForm(request.POST or None, instance=user, role=role)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f"{ROLES[role]} updated successfully.")
        return redirect('user_list', role=role)
    return render(request, 'accounts/user_form.html',
                  {'form': form, 'role': role, 'label': ROLES[role], 'mode': 'Edit'})


@role_required('admin')
def user_delete(request, role, pk):
    _check_role(role)
    if request.method == 'POST':
        user = get_object_or_404(User, pk=pk, role=role)
        user.delete()
        messages.success(request, f"{ROLES[role]} deleted.")
    return redirect('user_list', role=role)