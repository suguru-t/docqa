from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from documents.models import Document

from . import llm, services
from .forms import QuestionForm
from .models import Conversation


@login_required
@require_POST
def conversation_create(request, document_pk):
    """文書についての新しい会話を作り、チャット画面へ移動する。"""
    # 自分の文書についてだけ、会話を始められる
    document = get_object_or_404(Document, pk=document_pk, owner=request.user)
    conversation = Conversation.objects.create(owner=request.user, document=document)
    return redirect('conversation_detail', pk=conversation.pk)


@login_required
def conversation_detail(request, pk):
    """チャット画面。開くと履歴を表示し、質問が送られたら回答をもらう。"""
    conversation = get_object_or_404(Conversation, pk=pk, owner=request.user)

    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            try:
                services.ask(conversation, form.cleaned_data['question'])
            except llm.LLMError:
                messages.error(
                    request,
                    'AIから回答をもらえませんでした。少し待ってから、もう一度送ってください。',
                )
            # うまくいったときも、失敗したときも、同じ画面を開き直す
            return redirect('conversation_detail', pk=conversation.pk)
    else:
        form = QuestionForm()

    return render(request, 'chat/conversation.html', {'conversation': conversation, 'form': form})
