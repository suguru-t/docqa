from unittest import mock

from django.test import SimpleTestCase, override_settings

from chat import llm


# 本物の Gemini は呼ばない。genai.Client を偽物に差し替えて、渡した内容だけを調べる
@override_settings(LLM_BACKEND='gemini', LLM_API_KEY='test-key', LLM_MODEL='test-model')
class GeminiTests(SimpleTestCase):
    def test_sends_system_and_history_in_gemini_format(self):
        """指示と、Gemini の形に直したやり取りを送り、回答の文章を返す。"""
        with mock.patch('chat.llm.genai.Client') as client_class:
            create = client_class.return_value.interactions.create
            create.return_value.output_text = '赤です。'

            answer = llm.generate(
                '指示の文章',
                [
                    {'role': 'user', 'content': 'りんごは何色？'},
                    {'role': 'assistant', 'content': '赤です。'},
                    {'role': 'user', 'content': 'ほかには？'},
                ],
            )

        self.assertEqual(answer, '赤です。')
        client_class.assert_called_once_with(api_key='test-key')
        sent = create.call_args.kwargs
        self.assertEqual(sent['model'], 'test-model')
        self.assertEqual(sent['system_instruction'], '指示の文章')
        self.assertEqual(
            sent['input'],
            [
                {'type': 'user_input', 'content': [{'type': 'text', 'text': 'りんごは何色？'}]},
                {'type': 'model_output', 'content': [{'type': 'text', 'text': '赤です。'}]},
                {'type': 'user_input', 'content': [{'type': 'text', 'text': 'ほかには？'}]},
            ],
        )

    def test_raises_llm_error_when_api_call_fails(self):
        """Gemini の呼び出しが失敗したら、原因が何であっても LLMError にする。"""
        with mock.patch('chat.llm.genai.Client') as client_class:
            client_class.return_value.interactions.create.side_effect = RuntimeError('通信の失敗')

            # 失敗の記録が出力されるので、テストの間は受け止めて画面に出さない
            with self.assertLogs('chat.llm', level='ERROR'):
                with self.assertRaises(llm.LLMError):
                    llm.generate('指示', [{'role': 'user', 'content': '質問'}])

    @override_settings(LLM_API_KEY='')
    def test_raises_llm_error_when_api_key_is_missing(self):
        """APIキーが無いときは、Gemini を呼ばずに LLMError にする。"""
        with mock.patch('chat.llm.genai.Client') as client_class:
            with self.assertRaises(llm.LLMError):
                llm.generate('指示', [{'role': 'user', 'content': '質問'}])

        client_class.assert_not_called()
