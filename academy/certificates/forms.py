from django import forms

from courses.models import Course
from accounts.models import User

from .models import Certificate, CertificateTemplate


class CertificateGenerationForm(forms.ModelForm):
    student = forms.ModelChoiceField(
        queryset=User.objects.filter(role=User.Role.STUDENT, is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    course = forms.ModelChoiceField(
        queryset=Course.objects.filter(is_published=True),
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    template = forms.ModelChoiceField(
        queryset=CertificateTemplate.objects.filter(is_active=True),
        required=False, empty_label='Default Template',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    issued_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    metadata = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 4,
            'placeholder': 'Optional JSON metadata (scores, grades...)',
        }),
        help_text='Enter valid JSON or leave blank.',
    )

    class Meta:
        model = Certificate
        fields = ['student', 'course', 'template', 'issued_date', 'metadata']

    def clean_metadata(self):
        data = self.cleaned_data.get('metadata')
        if not data:
            return {}
        import json
        try:
            return json.loads(data)
        except json.JSONDecodeError:
            raise forms.ValidationError('Invalid JSON format.')
