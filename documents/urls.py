from django.urls import path

from . import views

urlpatterns = [
    path('upload/', views.upload, name='document_upload'),
    # <int:pk> は「ここに入る整数を、pk という名前でビューに渡す」の意味
    path('<int:pk>/', views.document_detail, name='document_detail'),
    path('<int:pk>/delete/', views.document_delete, name='document_delete'),
]
