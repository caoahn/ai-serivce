from django.urls import path

from .views import BehaviorExportCsvView, BehaviorLogView, BehaviorStatsView, UserBehaviorListView

urlpatterns = [
    path('log/', BehaviorLogView.as_view(), name='behavior-log'),
    path('user/<int:user_id>/', UserBehaviorListView.as_view(), name='behavior-by-user'),
    path('export-csv/', BehaviorExportCsvView.as_view(), name='behavior-export-csv'),
    path('stats/', BehaviorStatsView.as_view(), name='behavior-stats'),
]
