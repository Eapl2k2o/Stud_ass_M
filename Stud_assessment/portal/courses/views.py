from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.decorators import role_required
from .forms import CourseForm, EnrollForm, ModuleForm, TopicForm
from .models import Course, Enrollment, Module, Topic
from .permissions import check_course_access, manageable_courses


def _form_page(request, form, title, cancel_url):
    return render(request, 'courses/simple_form.html',
                  {'form': form, 'title': title, 'cancel_url': cancel_url})


def _course_url(course):
    return reverse('course_detail', args=[course.pk])


# ---------- Courses ----------
@role_required('admin', 'trainer')
def course_list(request):
    return render(request, 'courses/course_list.html',
                  {'courses': manageable_courses(request.user)})


@role_required('admin')
def course_add(request):
    form = CourseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        course = form.save()
        messages.success(request, 'Course created.')
        return redirect('course_detail', pk=course.pk)
    return _form_page(request, form, 'Add Course', reverse('course_list'))


@role_required('admin')
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Course updated.')
        return redirect('course_detail', pk=course.pk)
    return _form_page(request, form, 'Edit Course', _course_url(course))


@role_required('admin')
def course_delete(request, pk):
    if request.method == 'POST':
        get_object_or_404(Course, pk=pk).delete()
        messages.success(request, 'Course deleted.')
    return redirect('course_list')


@role_required('admin', 'trainer')
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    check_course_access(request.user, course)
    modules = course.modules.prefetch_related('topics__assessments')
    enrollments = course.enrollments.select_related('student')
    return render(request, 'courses/course_detail.html',
                  {'course': course, 'modules': modules, 'enrollments': enrollments})


# ---------- Modules ----------
@role_required('admin', 'trainer')
def module_add(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    check_course_access(request.user, course)
    form = ModuleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        module = form.save(commit=False)
        module.course = course
        module.save()
        messages.success(request, 'Module added.')
        return redirect('course_detail', pk=course.pk)
    return _form_page(request, form, f'Add Module to {course.name}', _course_url(course))


@role_required('admin', 'trainer')
def module_edit(request, pk):
    module = get_object_or_404(Module, pk=pk)
    check_course_access(request.user, module.course)
    form = ModuleForm(request.POST or None, instance=module)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Module updated.')
        return redirect('course_detail', pk=module.course_id)
    return _form_page(request, form, 'Edit Module', _course_url(module.course))


@role_required('admin', 'trainer')
def module_delete(request, pk):
    module = get_object_or_404(Module, pk=pk)
    check_course_access(request.user, module.course)
    if request.method == 'POST':
        module.delete()
        messages.success(request, 'Module deleted.')
    return redirect('course_detail', pk=module.course_id)


# ---------- Topics (daily syllabus) ----------
@role_required('admin', 'trainer')
def topic_add(request, module_pk):
    module = get_object_or_404(Module, pk=module_pk)
    check_course_access(request.user, module.course)
    form = TopicForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        topic = form.save(commit=False)
        topic.module = module
        topic.save()
        messages.success(request, 'Topic added.')
        return redirect('course_detail', pk=module.course_id)
    return _form_page(request, form, f'Add Topic to {module.title}', _course_url(module.course))


@role_required('admin', 'trainer')
def topic_edit(request, pk):
    topic = get_object_or_404(Topic, pk=pk)
    course = topic.module.course
    check_course_access(request.user, course)
    form = TopicForm(request.POST or None, instance=topic)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Topic updated.')
        return redirect('course_detail', pk=course.pk)
    return _form_page(request, form, 'Edit Topic', _course_url(course))


@role_required('admin', 'trainer')
def topic_delete(request, pk):
    topic = get_object_or_404(Topic, pk=pk)
    course = topic.module.course
    check_course_access(request.user, course)
    if request.method == 'POST':
        topic.delete()
        messages.success(request, 'Topic deleted.')
    return redirect('course_detail', pk=course.pk)


# ---------- Enrollment (admin only) ----------
@role_required('admin')
def enroll_students(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    form = EnrollForm(request.POST or None, course=course)
    if request.method == 'POST' and form.is_valid():
        for student in form.cleaned_data['students']:
            Enrollment.objects.get_or_create(student=student, course=course)
        messages.success(request, 'Students enrolled.')
        return redirect('course_detail', pk=course.pk)
    return _form_page(request, form, f'Enroll Students in {course.name}', _course_url(course))


@role_required('admin')
def unenroll(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk)
    course_id = enrollment.course_id
    if request.method == 'POST':
        enrollment.delete()
        messages.success(request, 'Student removed from course.')
    return redirect('course_detail', pk=course_id)