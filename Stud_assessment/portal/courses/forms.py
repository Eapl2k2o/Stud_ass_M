from django import forms
from accounts.models import User
from .models import Course, Module, Topic


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            w = f.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs['class'] = 'form-check-input'
            elif isinstance(w, forms.Select):   # also covers SelectMultiple
                w.attrs['class'] = 'form-select'
            else:
                w.attrs['class'] = 'form-control'


class CourseForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'description', 'trainers', 'is_active']
        help_texts = {'trainers': 'Hold Ctrl (or Cmd) to select multiple trainers.'}


class ModuleForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Module
        fields = ['title', 'order']


class TopicForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Topic
        fields = ['title', 'content', 'day_number', 'order']


class EnrollForm(forms.Form):
    students = forms.ModelMultipleChoiceField(
        queryset=User.objects.none(),
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': 10}),
        help_text='Hold Ctrl (or Cmd) to select multiple students.')

    def __init__(self, *args, course, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['students'].queryset = User.objects.filter(
            role='student', is_active=True).exclude(enrollments__course=course)