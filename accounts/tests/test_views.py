from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class SignupTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        """正しい入力で登録すると、ユーザーが作られ、ログイン済みでトップに移動する。"""
        response = self.client.post(
            reverse('signup'),
            {
                'username': 'newuser',
                'password1': 'test-pass-4821',
                'password2': 'test-pass-4821',
            },
        )

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(User.objects.filter(username='newuser').exists())


class LoginRequiredTests(TestCase):
    def test_home_redirects_to_login_when_logged_out(self):
        """未ログインでトップを開くと、ログイン画面に移動する。"""
        response = self.client.get(reverse('home'))

        self.assertRedirects(response, reverse('login') + '?next=/')
