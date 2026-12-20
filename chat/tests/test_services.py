from unittest import mock

from chat import llm, services
from chat.models import Message

from .base import ChatTestCase


class AskTests(ChatTestCase):
    def test_ask_saves_question_and_answer(self):
        """ask() を呼ぶと、質問と回答の2件が保存される。"""
        answer = services.ask(self.conversation, 'りんごは何色？')

        saved = list(self.conversation.messages.all())
        self.assertEqual(len(saved), 2)
        self.assertEqual(saved[0].role, Message.Role.USER)
        self.assertEqual(saved[0].content, 'りんごは何色？')
        self.assertEqual(saved[1].role, Message.Role.ASSISTANT)
        self.assertEqual(saved[1], answer)

    def test_ask_sends_document_text_and_history_to_llm(self):
        """LLMには、文書の本文と、これまでのやり取りが渡される。"""
        # generate を「呼ばれた内容を記録する偽物」に差し替える
        with mock.patch('chat.services.llm.generate', return_value='赤です。') as generate:
            services.ask(self.conversation, 'りんごは何色？')
            services.ask(self.conversation, 'ほかには？')

        # 2回目に呼ばれたときの中身を調べる
        system, messages = generate.call_args.args
        self.assertIn('りんごは赤い。', system)
        self.assertEqual(
            messages,
            [
                {'role': 'user', 'content': 'りんごは何色？'},
                {'role': 'assistant', 'content': '赤です。'},
                {'role': 'user', 'content': 'ほかには？'},
            ],
        )

    def test_ask_keeps_question_when_llm_fails(self):
        """LLMが失敗したときは LLMError が出るが、質問は保存されたまま残る。"""
        with mock.patch('chat.services.llm.generate', side_effect=llm.LLMError('失敗')):
            with self.assertRaises(llm.LLMError):
                services.ask(self.conversation, 'りんごは何色？')

        saved = list(self.conversation.messages.all())
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].content, 'りんごは何色？')
