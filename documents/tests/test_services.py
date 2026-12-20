from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings

from documents import services

from .base import TempMediaTestCase, make_file


class ExtractTextTests(SimpleTestCase):
    def test_returns_text_of_utf8_file(self):
        """UTF-8のファイルから、本文をそのまま取り出せる。"""
        text = services.extract_text(make_file(text='# メモ\nこんにちは'))

        self.assertEqual(text, '# メモ\nこんにちは')

    def test_raises_error_for_non_utf8_file(self):
        """UTF-8以外のファイルは、文字化けさせずにエラーにする。"""
        shift_jis_file = SimpleUploadedFile('memo.txt', 'こんにちは'.encode('shift_jis'))

        with self.assertRaises(services.ExtractionError):
            services.extract_text(shift_jis_file)


class CreateDocumentTests(TempMediaTestCase):
    @override_settings(DOCUMENT_MAX_TEXT_CHARS=5)
    def test_truncates_text_longer_than_limit(self):
        """上限より長い本文は、上限の文字数で切り、切ったことを返す。"""
        owner = User.objects.create_user('alice', password='test-pass-4821')

        document, truncated = services.create_document(owner, '', make_file(text='あいうえおかきくけこ'))

        self.assertEqual(document.extracted_text, 'あいうえお')
        self.assertTrue(truncated)
