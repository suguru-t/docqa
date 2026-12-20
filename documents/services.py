from django.conf import settings

from .models import Document


class ExtractionError(Exception):
    """ファイルから本文を取り出せなかったときに投げる。"""


def create_document(owner, title, uploaded_file, memo='') -> tuple[Document, bool]:
    """アップロードされたファイルから Document を作って保存する。

    返すのは (保存した文書, 本文を上限で切ったかどうか) の組。
    本文を読み取れないときは ExtractionError を投げ、何も保存しない。
    """
    text = extract_text(uploaded_file)

    limit = settings.DOCUMENT_MAX_TEXT_CHARS
    truncated = len(text) > limit
    if truncated:
        text = text[:limit]

    document = Document.objects.create(
        owner=owner,
        # タイトルが空欄なら、ファイル名を使う
        title=title or uploaded_file.name[:200],
        memo=memo,
        file=uploaded_file,
        extracted_text=text,
    )
    return document, truncated


def delete_document(document) -> None:
    """文書を削除する。DBの行だけでなく、保存したファイルの実体も消す。"""
    # DBの行を消しても、Djangoはファイルを自動では消さない。
    # save=False は「ファイルを消したあと、モデルを保存し直さない」の意味。直後に行ごと消すため。
    document.file.delete(save=False)
    document.delete()


def extract_text(uploaded_file) -> str:
    """アップロードされたテキストファイルの中身を、文字列にして返す。

    対応する文字コードは UTF-8 のみ。読めないときは ExtractionError を投げる。
    """
    data = uploaded_file.read()

    try:
        # 'utf-8-sig' は UTF-8 と同じだが、先頭に BOM という目印があれば取り除く。
        # Windowsのメモ帳などが付けることがある。
        return data.decode('utf-8-sig')
    except UnicodeDecodeError as error:
        raise ExtractionError(
            'ファイルを読み取れませんでした。文字コードを UTF-8 にして保存し直してください。'
        ) from error
