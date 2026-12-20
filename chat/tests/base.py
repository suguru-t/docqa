from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from chat.models import Conversation
from documents.models import Document


# テストでは必ず偽物のLLMを使う。本物のAPIを呼ばないようにするため
@override_settings(LLM_BACKEND='fake')
class ChatTestCase(TestCase):
    """chat のテストの共通の準備。alice と、alice の文書と会話を用意する。"""

    def setUp(self):
        self.alice = User.objects.create_user('alice', password='test-pass-4821')
        self.document = make_document(self.alice, 'りんごは赤い。')
        self.conversation = Conversation.objects.create(owner=self.alice, document=self.document)


def make_document(owner, text):
    """テスト用の文書を作る。ファイルの実体は作らず、本文だけを入れる。"""
    return Document.objects.create(
        owner=owner,
        title='テスト用の文書',
        file='documents/test.txt',
        extracted_text=text,
    )
