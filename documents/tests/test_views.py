from django.contrib.auth.models import User
from django.test import override_settings
from django.urls import reverse

from documents import services
from documents.models import Document

from .base import TempMediaTestCase, make_file


class DocumentViewTestCase(TempMediaTestCase):
    """ビューのテストの共通の準備。alice としてログインし、他人として bob を用意する。"""

    def setUp(self):
        super().setUp()
        self.alice = User.objects.create_user('alice', password='test-pass-4821')
        self.bob = User.objects.create_user('bob', password='test-pass-4821')
        self.client.force_login(self.alice)


class UploadTests(DocumentViewTestCase):
    def test_upload_saves_extracted_text(self):
        """アップロードすると、自分の文書として保存され、extracted_text に本文が入る。"""
        response = self.client.post(
            reverse('document_upload'),
            {'file': make_file('memo.txt', 'こんにちは')},
        )

        self.assertRedirects(response, reverse('home'))
        document = Document.objects.get()
        self.assertEqual(document.extracted_text, 'こんにちは')
        self.assertEqual(document.owner, self.alice)
        # タイトルを空欄にしたので、ファイル名が使われる
        self.assertEqual(document.title, 'memo.txt')

    def test_upload_rejects_disallowed_extension(self):
        """.txt と .md 以外の拡張子は拒否され、何も保存されない。"""
        response = self.client.post(
            reverse('document_upload'),
            {'file': make_file('memo.pdf')},
        )

        self.assertContains(response, 'アップロードできるのは .txt と .md のファイルだけです。')
        self.assertEqual(Document.objects.count(), 0)

    @override_settings(DOCUMENT_MAX_UPLOAD_BYTES=10)
    def test_upload_rejects_too_large_file(self):
        """上限より大きいファイルは拒否され、何も保存されない。"""
        response = self.client.post(
            reverse('document_upload'),
            {'file': make_file(text='a' * 11)},
        )

        self.assertContains(response, 'ファイルが大きすぎます。')
        self.assertEqual(Document.objects.count(), 0)


class OwnershipTests(DocumentViewTestCase):
    """他人のデータを見せない、変えさせないことの確認。"""

    def setUp(self):
        super().setUp()
        self.mine, _ = services.create_document(self.alice, 'aliceの文書', make_file())
        self.theirs, _ = services.create_document(self.bob, 'bobの文書', make_file())

    def test_list_shows_only_own_documents(self):
        """一覧には、自分の文書だけが出る。"""
        response = self.client.get(reverse('home'))

        self.assertContains(response, 'aliceの文書')
        self.assertNotContains(response, 'bobの文書')

    def test_detail_of_own_document_is_shown(self):
        """自分の文書の詳細は開ける。"""
        response = self.client.get(reverse('document_detail', args=[self.mine.pk]))

        self.assertContains(response, 'aliceの文書')

    def test_detail_of_other_users_document_returns_404(self):
        """他人の文書の詳細を開くと、404になる。"""
        response = self.client.get(reverse('document_detail', args=[self.theirs.pk]))

        self.assertEqual(response.status_code, 404)

    def test_delete_removes_own_document(self):
        """自分の文書は削除できる。"""
        response = self.client.post(reverse('document_delete', args=[self.mine.pk]))

        self.assertRedirects(response, reverse('home'))
        self.assertFalse(Document.objects.filter(pk=self.mine.pk).exists())

    def test_delete_of_other_users_document_returns_404(self):
        """他人の文書を削除しようとすると404になり、文書は残る。"""
        response = self.client.post(reverse('document_delete', args=[self.theirs.pk]))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Document.objects.filter(pk=self.theirs.pk).exists())
