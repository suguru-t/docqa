from django.urls import path

from . import views

urlpatterns = [
    path(
        'documents/<int:document_pk>/conversations/new/',
        views.conversation_create,
        name='conversation_create',
    ),
    path('conversations/<int:pk>/', views.conversation_detail, name='conversation_detail'),
]
