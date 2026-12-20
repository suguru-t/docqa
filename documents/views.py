from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import services
from .forms import DocumentUploadForm
from .models import Document


@login_required
def document_list(request):
    # 自分の文書だけを、新しい順に取り出す
    documents = Document.objects.filter(owner=request.user).order_by('-created_at')
    return render(request, 'documents/list.html', {'documents': documents})


@login_required
def document_detail(request, pk):
    # 自分の文書の中から探す。無い場合も、他人の文書だった場合も、同じ404にする
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    # この文書についての会話を、新しい順に取り出す
    conversations = document.conversation_set.order_by('-created_at')
    return render(
        request,
        'documents/detail.html',
        {'document': document, 'conversations': conversations},
    )


@login_required
@require_POST
def document_delete(request, pk):
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    title = document.title
    services.delete_document(document)
    messages.success(request, f'「{title}」を削除しました。')
    return redirect('home')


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
                    memo=form.cleaned_data['memo'],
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
