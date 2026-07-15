from django import forms

from .models import Course


class CourseSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label='Search',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search courses...',
        }),
    )
    category = forms.ChoiceField(
        required=False,
        label='Category',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    difficulty = forms.ChoiceField(
        required=False,
        label='Difficulty',
        choices=[('', 'All Levels')] + list(Course.Difficulty.choices),
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Category
        categories = Category.objects.all()
        cat_choices = [('', 'All Categories')] + [(c.slug, c.name) for c in categories]
        self.fields['category'].choices = cat_choices


class CourseEnrollForm(forms.Form):
    course_id = forms.IntegerField(widget=forms.HiddenInput())
    agree_terms = forms.BooleanField(
        label='I agree to the terms and conditions',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )
