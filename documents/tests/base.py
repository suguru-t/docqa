import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase


class TempMediaTestCase(TestCase):
    """ファイルを保存するテストの土台。

    テストの間だけ、アップロードの保存先を一時フォルダに切り替える。
    手元の media/ にテスト用のファイルが残らないようにするため。
    """

    def setUp(self):
        # 一時フォルダを作る。テストが終わると、中身ごと自動で消える
        temp_dir = self.enterContext(tempfile.TemporaryDirectory(ignore_cleanup_errors=True))
        # テストの間だけ、設定の MEDIA_ROOT を一時フォルダに差し替える
        self.enterContext(self.settings(MEDIA_ROOT=temp_dir))


def make_file(name='memo.txt', text='こんにちは'):
    """テスト用の、アップロードされたファイルを作る。"""
    return SimpleUploadedFile(name, text.encode('utf-8'))
