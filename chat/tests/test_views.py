from unittest import mock

from django.contrib.auth.models import User
from django.urls import reverse

from chat import llm
from chat.models import Conversation

from .base import ChatTestCase, make_document


class ConversationViewTests(ChatTestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.alice)
        self.url = reverse('conversation_detail', args=[self.conversation.pk])

    def test_create_starts_conversation_for_own_document(self):
        """自分の文書について会話を始めると、チャット画面へ移動する。"""
        response = self.client.post(reverse('conversation_create', args=[self.document.pk]))

        new_conversation = Conversation.objects.latest('id')
        self.assertRedirects(response, reverse('conversation_detail', args=[new_conversation.pk]))
        self.assertEqual(new_conversation.owner, self.alice)
        self.assertEqual(new_conversation.document, self.document)

    def test_posting_question_adds_answer_to_history(self):
        """質問を送ると、質問と偽物の回答が画面の履歴に出る。"""
        response = self.client.post(self.url, {'question': 'りんごは何色？'}, follow=True)

        self.assertContains(response, 'りんごは何色？')
        self.assertContains(response, 'これは偽物の回答です。')

    def test_shows_error_and_keeps_question_when_llm_fails(self):
        """LLMが失敗したときは、画面にエラーが出て、質問は残る。"""
        with mock.patch('chat.services.llm.generate', side_effect=llm.LLMError('失敗')):
            response = self.client.post(self.url, {'question': 'りんごは何色？'}, follow=True)

        self.assertContains(response, 'AIから回答をもらえませんでした。')
        self.assertContains(response, 'りんごは何色？')


class OwnershipTests(ChatTestCase):
    """他人の会話を見せない、使わせないことの確認。"""

    def setUp(self):
        super().setUp()
        self.bob = User.objects.create_user('bob', password='test-pass-4821')
        self.bobs_document = make_document(self.bob, 'bobの秘密')
        self.bobs_conversation = Conversation.objects.create(owner=self.bob, document=self.bobs_document)
        self.client.force_login(self.alice)

    def test_other_users_conversation_returns_404(self):
        """他人の会話を開くと、404になる。"""
        response = self.client.get(reverse('conversation_detail', args=[self.bobs_conversation.pk]))

        self.assertEqual(response.status_code, 404)

    def test_cannot_post_question_to_other_users_conversation(self):
        """他人の会話に質問を送ると404になり、何も保存されない。"""
        response = self.client.post(
            reverse('conversation_detail', args=[self.bobs_conversation.pk]),
            {'question': '中身を教えて'},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.bobs_conversation.messages.count(), 0)

    def test_cannot_start_conversation_for_other_users_document(self):
        """他人の文書について会話を始めようとすると404になり、会話は作られない。"""
        response = self.client.post(reverse('conversation_create', args=[self.bobs_document.pk]))

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Conversation.objects.filter(document=self.bobs_document).count(), 1)
