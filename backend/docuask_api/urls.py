from django.urls import path
from .views import (
    SessionView,
    DocumentListView,
    DocumentDetailView,
    ChatView,
    FeedbackView,
    ConfigView,
    StatsView,
    SeedPolicyView
)

urlpatterns = [
    path('session', SessionView.as_view(), name='session'),
    path('documents', DocumentListView.as_view(), name='documents-list'),
    path('documents/<str:doc_id>', DocumentDetailView.as_view(), name='document-detail'),
    path('chat', ChatView.as_view(), name='chat'),
    path('feedback', FeedbackView.as_view(), name='feedback'),
    path('config', ConfigView.as_view(), name='config'),
    path('stats', StatsView.as_view(), name='stats'),
    path('seed_policy', SeedPolicyView.as_view(), name='seed-policy'),
]
