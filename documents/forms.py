from pathlib import Path

from django import forms
from django.conf import settings

ALLOWED_EXTENSIONS = ['.txt', '.md']


class DocumentUploadForm(forms.Form):
    title = forms.CharField(
        label='タイトル',
        max_length=200,
        required=False,
        help_text='空欄のときは、ファイル名をタイトルにします。',
    )
    memo = forms.CharField(
        label='メモ',
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
    )
    file = forms.FileField(
        label='ファイル',
        help_text='.txt か .md のファイル。1MBまで。',
    )

    def clean_file(self):
        """file 欄の検査。問題があれば ValidationError を投げ、無ければファイルを返す。"""
        uploaded_file = self.cleaned_data['file']

        extension = Path(uploaded_file.name).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError('アップロードできるのは .txt と .md のファイルだけです。')

        if uploaded_file.size > settings.DOCUMENT_MAX_UPLOAD_BYTES:
            raise forms.ValidationError('ファイルが大きすぎます。1MB以下にしてください。')

        return uploaded_file
