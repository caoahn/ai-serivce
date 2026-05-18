from django.urls import path

from .views import ChatHistoryView, ChatView, GraphRecommendationView, GraphStatusView, GraphSyncView

urlpatterns = [
    path('', ChatView.as_view(), name='chat'),
    path('history/<int:user_id>/', ChatHistoryView.as_view(), name='chat-history'),
    path('graph/status/', GraphStatusView.as_view(), name='graph-status'),
    path('graph/sync/', GraphSyncView.as_view(), name='graph-sync'),
    path('graph/recommendations/<int:user_id>/', GraphRecommendationView.as_view(), name='graph-recommendations'),
]
