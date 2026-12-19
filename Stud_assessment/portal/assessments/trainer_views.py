from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import role_required
from courses.permissions import manageable_courses
from .forms import EvaluationForm
from .models import Submission


def _submissions_for(user):
    return Submission.objects.filter(
        assessment__topic__module__course__in=manageable_courses(user)
    ).select_related('student', 'assessment__topic__module__course')


@role_required('trainer')
def trainer_dashboard(request):
    subs = _submissions_for(request.user)
    return render(request, 'assessments/trainer_dashboard.html', {
        'courses': manageable_courses(request.user),
        'pending': subs.filter(status='submitted').count(),
        'done': subs.filter(status='evaluated').count(),
    })


@role_required('admin', 'trainer')
def submission_list(request):
    subs = _submissions_for(request.user).order_by('-submitted_at')
    status = request.GET.get('status', '')
    if status in ('submitted', 'evaluated'):
        subs = subs.filter(status=status)
    return render(request, 'assessments/submission_list.html',
                  {'submissions': subs, 'status': status})


@role_required('admin', 'trainer')
def submission_review(request, pk):
    submission = get_object_or_404(_submissions_for(request.user), pk=pk)
    form = EvaluationForm(request.POST or None, instance=submission)
    if request.method == 'POST' and form.is_valid():
        s = form.save(commit=False)
        s.status = Submission.Status.EVALUATED
        s.evaluated_by = request.user
        s.evaluated_at = timezone.now()
        s.save()
        messages.success(request, 'Evaluation saved. The student can now see the marks.')
        return redirect('submission_list')
    return render(request, 'assessments/submission_review.html', {
        'submission': submission, 'form': form,
        'files': submission.files.all(),
        'questions': submission.assessment.questions.all(),
    })