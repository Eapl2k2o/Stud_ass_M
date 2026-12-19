import os
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from courses.models import Topic

ALLOWED_EXT = ['.pdf', '.docx', '.zip', '.py', '.png', '.jpg', '.jpeg']


def validate_file_ext(f):
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in ALLOWED_EXT:
        raise ValidationError(f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXT)}")


def submission_path(instance, filename):
    sub = instance.submission
    return f"submissions/{sub.assessment_id}/{sub.student_id}/{filename}"


class Assessment(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='assessments')
    title = models.CharField(max_length=200)
    instructions = models.TextField(blank=True)
    max_marks = models.PositiveIntegerField(default=10)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, related_name='assessments_created')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.topic})"


class Question(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Q{self.order}: {self.text[:50]}"


class Submission(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = 'submitted', 'Submitted'
        EVALUATED = 'evaluated', 'Evaluated'

    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='submissions')
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.SUBMITTED)
    marks = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)
    evaluated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                     null=True, blank=True, related_name='evaluations')
    evaluated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('assessment', 'student')

    def __str__(self):
        return f"{self.student} - {self.assessment}"


class SubmissionFile(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to=submission_path, validators=[validate_file_ext])
    uploaded_at = models.DateTimeField(auto_now_add=True)

    @property
    def filename(self):
        return os.path.basename(self.file.name)

    def __str__(self):
        return self.filename