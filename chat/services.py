from . import llm
from .models import Message

# LLMへの指示。{text} の部分に、文書の本文が入る
SYSTEM_PROMPT = """あなたは、ユーザーがアップロードした文書について質問に答えるアシスタントです。
下の文書に書かれている内容だけをもとに、日本語で答えてください。
文書に書かれていないことを聞かれたら、文書からは分からないと答えてください。
ただし、文書の内容から常識で確実に分かること（曜日の前後や、簡単な計算など）は、答えてかまいません。

<document>
{text}
</document>"""


def ask(conversation, question) -> Message:
    """会話に質問を1つ追加し、LLMの回答を保存して返す。

    LLMから回答をもらえなかったときは llm.LLMError が出る。その場合も質問は保存されたまま残る。
    """
    # 1. 質問を保存する
    Message.objects.create(
        conversation=conversation,
        role=Message.Role.USER,
        content=question,
    )

    # 2. LLMに渡すものを用意する。指示（文書の本文つき）と、これまでのやり取り
    system = SYSTEM_PROMPT.format(text=conversation.document.extracted_text)
    messages = [
        {'role': message.role, 'content': message.content}
        for message in conversation.messages.all()
    ]

    # 3. LLMに聞く
    answer = llm.generate(system, messages)

    # 4. 回答を保存して返す
    return Message.objects.create(
        conversation=conversation,
        role=Message.Role.ASSISTANT,
        content=answer,
    )
