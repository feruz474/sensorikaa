from django import forms

from .models import Answer, Question


class QuizForm(forms.Form):
    def __init__(self, questions, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.questions = questions

        for q in questions:
            answers = q.answers.all()
            choices = [(a.pk, a.text) for a in answers]

            if q.question_type == Question.QuestionType.TRUE_FALSE:
                field = forms.ChoiceField(
                    choices=[('', '-- Select --')] + choices,
                    widget=forms.Select(attrs={'class': 'form-select'}),
                    label=q.text,
                )
            elif q.question_type == Question.QuestionType.MULTIPLE_CHOICE:
                field = forms.MultipleChoiceField(
                    choices=choices,
                    widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
                    label=q.text,
                )
            else:
                field = forms.ChoiceField(
                    choices=[('', '-- Select --')] + choices,
                    widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
                    label=q.text,
                )

            field.required = True
            self.fields[f'question_{q.pk}'] = field

    def get_selected_answers(self):
        result = {}
        for name, value in self.cleaned_data.items():
            if name.startswith('question_'):
                qid = int(name.replace('question_', ''))
                if isinstance(value, list):
                    result[qid] = list(map(int, value))
                else:
                    result[qid] = int(value) if value else None
        return result
