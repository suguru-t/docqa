class ExtractionError(Exception):
    """ファイルから本文を取り出せなかったときに投げる。"""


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
