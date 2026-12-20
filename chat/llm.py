import logging

from django.conf import settings
from google import genai

logger = logging.getLogger(__name__)

# 私たちの役割の名前を、Gemini の呼び方に直すための対応表
GEMINI_STEP_TYPES = {
    'user': 'user_input',
    'assistant': 'model_output',
}


class LLMError(Exception):
    """LLMから回答をもらえなかったときに投げる。"""


def generate(system: str, messages: list[dict]) -> str:
    """LLMに質問を送り、回答の文章を返す。

    system   : LLMへの指示（どう振る舞うか）。
    messages : これまでのやり取り。{"role": "user" か "assistant", "content": 文章} のリスト。
    """
    if settings.LLM_BACKEND == 'fake':
        # 偽物。本物のLLMを呼ばずに、決まった文章を返す
        return 'これは偽物の回答です。本物のLLMはまだつないでいません。'

    if settings.LLM_BACKEND == 'gemini':
        return _generate_with_gemini(system, messages)

    raise LLMError(f'LLM_BACKEND="{settings.LLM_BACKEND}" には対応していません。')


def _generate_with_gemini(system: str, messages: list[dict]) -> str:
    """Google の Gemini に質問を送り、回答の文章を返す。"""
    if not settings.LLM_API_KEY:
        raise LLMError('LLM_API_KEY が設定されていません。')

    # やり取りを、Gemini が受け取れる形に直す
    history = [
        {
            'type': GEMINI_STEP_TYPES[message['role']],
            'content': [{'type': 'text', 'text': message['content']}],
        }
        for message in messages
    ]

    try:
        client = genai.Client(api_key=settings.LLM_API_KEY)
        interaction = client.interactions.create(
            model=settings.LLM_MODEL,
            system_instruction=system,
            input=history,
            # 送った内容を、Google 側に会話として保存しない
            store=False,
            # この秒数を過ぎても返事が無ければ、あきらめる
            timeout=settings.LLM_TIMEOUT_SECONDS,
        )
    except Exception as error:
        # 通信の失敗、時間切れ、回数の上限、キーの誤りなど。
        # 原因が何であっても、呼び出し元には LLMError の1種類だけを伝える。
        # 調べるときのために、本当の原因はサーバーの記録に残す。
        logger.exception('Gemini の呼び出しに失敗しました。')
        raise LLMError('LLMから回答をもらえませんでした。') from error

    answer = interaction.output_text
    if not answer:
        raise LLMError('LLMの回答が空でした。')
    return answer
