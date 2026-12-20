"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path

from documents import views as documents_views

urlpatterns = [
    # トップページは、自分の文書の一覧
    path('', documents_views.document_list, name='home'),
    path('admin/', admin.site.urls),
    # 'accounts/' で始まるURLは accounts/urls.py に任せる
    path('accounts/', include('accounts.urls')),
    path('documents/', include('documents.urls')),
    # 会話のURL。/documents/<id>/conversations/new/ と /conversations/<id>/
    path('', include('chat.urls')),
]
