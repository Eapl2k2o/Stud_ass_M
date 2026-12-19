from django.core.exceptions import PermissionDenied
from .models import Course


def manageable_courses(user):
    """Admin: all courses. Trainer: only assigned courses."""
    if user.role == 'admin':
        return Course.objects.all()
    return Course.objects.filter(trainers=user)


def check_course_access(user, course):
    if not manageable_courses(user).filter(pk=course.pk).exists():
        raise PermissionDenied