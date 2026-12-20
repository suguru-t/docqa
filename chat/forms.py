from django import forms


class QuestionForm(forms.Form):
    question = forms.CharField(
        label='質問',
        max_length=2000,
        widget=forms.Textarea(attrs={'rows': 3}),
    )
