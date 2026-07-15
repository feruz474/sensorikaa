from django import forms

from .models import HomeworkSubmission


class HomeworkSubmissionForm(forms.ModelForm):
    class Meta:
        model = HomeworkSubmission
        fields = ('file', 'content')
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8,
                'placeholder': 'Write your answer here...',
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
            }),
        }

    def clean(self):
        cleaned = super().clean()
        file = cleaned.get('file')
        content = cleaned.get('content')
        if not file and not content:
            raise forms.ValidationError('Please provide either a file or text content.')
        return cleaned


class HomeworkGradeForm(forms.Form):
    score = forms.IntegerField(
        min_value=0, required=True,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
    )
    feedback = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Provide feedback to the student...',
        }),
    )

    def __init__(self, max_score=100, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['score'].max_value = max_score
        self.fields['score'].widget.attrs['max'] = max_score
        self.fields['score'].widget.attrs['placeholder'] = f'0-{max_score}'
