from django import forms


class LessonNoteForm(forms.Form):
    lesson_id = forms.IntegerField(widget=forms.HiddenInput())
    note = forms.CharField(
        label='Your Notes',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 6,
            'placeholder': 'Write your notes for this lesson...',
        }),
    )
