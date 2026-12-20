from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from . import services
from .forms import DocumentUploadForm


@login_required
def upload(request):
    if request.method == 'POST':
        # ファイルは request.POST ではなく request.FILES に入っている
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                document, truncated = services.create_document(
                    owner=request.user,
                    title=form.cleaned_data['title'],
                    uploaded_file=form.cleaned_data['file'],
                )
            except services.ExtractionError as error:
                # 本文を読み取れなかった。file 欄のエラーとして画面に出す
                form.add_error('file', str(error))
            else:
                messages.success(request, f'「{document.title}」をアップロードしました。')
                if truncated:
                    messages.warning(
                        request,
                        '文書が長いため、先頭の一部だけを保存しました。'
                        '質問への回答には、保存した部分だけが使われます。',
                    )
                return redirect('home')
    else:
        form = DocumentUploadForm()

    return render(request, 'documents/upload.html', {'form': form})
