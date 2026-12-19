from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import role_required
from courses.models import Course, Enrollment
from .models import Assessment, Submission, SubmissionFile, validate_file_ext

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB per file


def _enrolled_course_or_403(user, course):
    if not Enrollment.objects.filter(student=user, course=course).exists():
        raise PermissionDenied


@role_required('student')
def student_dashboard(request):
    courses = Course.objects.filter(enrollments__student=request.user, is_active=True)
    subs = Submission.objects.filter(student=request.user)
    return render(request, 'assessments/student_dashboard.html', {
        'courses': courses,
        'total': subs.count(),
        'evaluated': subs.filter(status='evaluated').count(),
    })


@role_required('student')
def student_course(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    _enrolled_course_or_403(request.user, course)
    subs = {s.assessment_id: s for s in Submission.objects.filter(
        student=request.user, assessment__topic__module__course=course)}
    modules = course.modules.prefetch_related('topics__assessments')
    for m in modules:
        for t in m.topics.all():
            for a in t.assessments.all():
                a.my_sub = subs.get(a.id)
    return render(request, 'assessments/student_course.html',
                  {'course': course, 'modules': modules})


@role_required('student')
def assessment_submit(request, pk):
    assessment = get_object_or_404(Assessment, pk=pk)
    course = assessment.topic.module.course
    _enrolled_course_or_403(request.user, course)
    submission = Submission.objects.filter(assessment=assessment, student=request.user).first()
    locked = bool(submission and submission.status == Submission.Status.EVALUATED)

    if request.method == 'POST':
        if locked:
            messages.error(request, 'This assessment is already evaluated and cannot be changed.')
            return redirect('assessment_submit', pk=pk)

        files = request.FILES.getlist('files')
        if not files:
            messages.error(request, 'Please choose at least one file.')
            return redirect('assessment_submit', pk=pk)

        errors = []
        for f in files:
            try:
                validate_file_ext(f)
            except ValidationError as e:
                errors.append(f"{f.name}: {e.messages[0]}")
            if f.size > MAX_FILE_SIZE:
                errors.append(f"{f.name}: larger than 10 MB.")
        if errors:
            for e in errors:
                messages.error(request, e)
            return redirect('assessment_submit', pk=pk)

        with transaction.atomic():
            submission, _ = Submission.objects.get_or_create(
                assessment=assessment, student=request.user)
            for f in files:
                SubmissionFile.objects.create(submission=submission, file=f)
        messages.success(request, f'{len(files)} file(s) uploaded successfully.')
        return redirect('assessment_submit', pk=pk)

    return render(request, 'assessments/assessment_submit.html', {
        'assessment': assessment, 'course': course,
        'submission': submission, 'locked': locked,
        'questions': assessment.questions.all(),
    })


@role_required('student')
def file_delete(request, pk):
    f = get_object_or_404(SubmissionFile, pk=pk, submission__student=request.user)
    assessment_id = f.submission.assessment_id
    if request.method == 'POST':
        if f.submission.status == Submission.Status.EVALUATED:
            messages.error(request, 'Evaluated work cannot be changed.')
        else:
            f.file.delete(save=False)
            f.delete()
            messages.success(request, 'File removed.')
    return redirect('assessment_submit', pk=assessment_id)


@role_required('student')
def my_results(request):
    subs = Submission.objects.filter(student=request.user).select_related(
        'assessment__topic__module__course', 'evaluated_by').order_by('-submitted_at')
    return render(request, 'assessments/my_results.html', {'submissions': subs})