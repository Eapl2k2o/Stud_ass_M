from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import role_required
from courses.models import Topic
from courses.permissions import check_course_access
from .forms import AssessmentForm, QuestionFormSet
from .models import Assessment


def _assessment_form(request, topic, assessment):
    course = topic.module.course
    form = AssessmentForm(request.POST or None, instance=assessment)
    formset = QuestionFormSet(request.POST or None, instance=assessment)
    if request.method == 'POST' and form.is_valid() and formset.is_valid():
        with transaction.atomic():
            obj = form.save(commit=False)
            obj.topic = topic
            if not obj.created_by_id:
                obj.created_by = request.user
            obj.save()
            formset.instance = obj
            formset.save()
        messages.success(request, 'Assessment saved.')
        return redirect('course_detail', pk=course.pk)
    return render(request, 'assessments/assessment_form.html',
                  {'form': form, 'formset': formset, 'topic': topic, 'course': course,
                   'mode': 'Edit' if assessment else 'Add'})


@role_required('admin', 'trainer')
def assessment_add(request, topic_pk):
    topic = get_object_or_404(Topic, pk=topic_pk)
    check_course_access(request.user, topic.module.course)
    return _assessment_form(request, topic, None)


@role_required('admin', 'trainer')
def assessment_edit(request, pk):
    assessment = get_object_or_404(Assessment, pk=pk)
    check_course_access(request.user, assessment.topic.module.course)
    return _assessment_form(request, assessment.topic, assessment)


@role_required('admin', 'trainer')
def assessment_delete(request, pk):
    assessment = get_object_or_404(Assessment, pk=pk)
    course = assessment.topic.module.course
    check_course_access(request.user, course)
    if request.method == 'POST':
        assessment.delete()
        messages.success(request, 'Assessment deleted.')
    return redirect('course_detail', pk=course.pk)