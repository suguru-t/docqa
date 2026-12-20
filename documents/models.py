from django.conf import settings
from django.db import models


class Document(models.Model):
    # 文書の持ち主。ユーザーが削除されたら、その人の文書も一緒に削除する
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    memo = models.TextField(blank=True)
    # ファイルの実体は MEDIA_ROOT/documents/ に保存され、DBにはその場所だけが入る
    file = models.FileField(upload_to='documents/')
    # アップロード時にファイルから取り出した本文。LLMにはこれを渡す
    extracted_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
