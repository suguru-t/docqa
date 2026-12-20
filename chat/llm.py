from django.conf import settings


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

    raise LLMError(f'LLM_BACKEND="{settings.LLM_BACKEND}" には対応していません。')
