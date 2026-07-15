from django import forms

from courses.models import Course

from .models import Payment


class PaymentForm(forms.ModelForm):
    course = forms.ModelChoiceField(
        queryset=Course.objects.filter(is_published=True),
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    amount = forms.DecimalField(
        max_digits=10, decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control', 'step': '0.01',
        }),
    )
    currency = forms.ChoiceField(
        choices=[('USD', 'USD'), ('EUR', 'EUR'), ('UZS', 'UZS')],
        initial='USD',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    payment_method = forms.ChoiceField(
        choices=Payment.Method.choices,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Payment
        fields = ['course', 'amount', 'currency', 'payment_method']


class PaymentFilterForm(forms.Form):
    course = forms.ModelChoiceField(
        queryset=Course.objects.filter(is_published=True),
        required=False, empty_label='All Courses',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    status = forms.ChoiceField(
        choices=[('', 'All Statuses')] + Payment.Status.choices,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
