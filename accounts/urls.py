from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    # ログインの処理はDjango標準のビューに任せ、テンプレートだけ自分のものを指定する
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='accounts/login.html'),
        name='login',
    ),
    # ログアウトも標準のビューに任せる。POSTだけを受け付ける
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
