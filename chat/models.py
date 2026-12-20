from django.conf import settings
from django.db import models

from documents.models import Document


class Conversation(models.Model):
    """1つの文書についての、ひと続きの会話。"""

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    # 文書が削除されたら、その文書についての会話も一緒に削除する
    document = models.ForeignKey(Document, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.document.title} の会話 ({self.pk})'


class Message(models.Model):
    """会話の中の発言1つ。ユーザーの質問か、アシスタントの回答。"""

    class Role(models.TextChoices):
        # 左がDBに保存する値、右が画面に出す名前
        USER = 'user', 'あなた'
        ASSISTANT = 'assistant', 'アシスタント'

    # related_name='messages' で、conversation.messages と書いて発言の一覧を取れる
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
    )
    role = models.CharField(max_length=10, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # 取り出すときは、いつも古い順。同時刻のときは、保存した順（id）にする
        ordering = ['created_at', 'id']

    def __str__(self):
        return f'{self.role}: {self.content[:30]}'
