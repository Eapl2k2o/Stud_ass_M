from django import forms
from .models import Assessment, Question, Submission

QuestionFormSet = forms.inlineformset_factory(
    Assessment, Question,
    fields=['text', 'order'],
    extra=3, can_delete=True,
    widgets={
        'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 2,
                                      'placeholder': 'Write the question here'}),
        'order': forms.NumberInput(attrs={'class': 'form-control'}),
    },
)


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ['title', 'instructions', 'max_marks']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'max_marks': forms.NumberInput(attrs={'class': 'form-control'}),
        }
class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['marks', 'feedback']
        widgets = {
            'marks': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'min': 0}),
            'feedback': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['marks'].required = True

    def clean_marks(self):
        marks = self.cleaned_data['marks']
        max_marks = self.instance.assessment.max_marks
        if marks < 0 or marks > max_marks:
            raise forms.ValidationError(f'Marks must be between 0 and {max_marks}.')
        return marks