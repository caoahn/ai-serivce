from django.urls import path

from .views import EvaluateModelView, GenerateDataView, PredictActionView, RecommendationView, TrainModelView

urlpatterns = [
    path('generate-data/', GenerateDataView.as_view(), name='ai-generate-data'),
    path('train/', TrainModelView.as_view(), name='ai-train'),
    path('evaluate/', EvaluateModelView.as_view(), name='ai-evaluate'),
    path('predict-action/', PredictActionView.as_view(), name='ai-predict-action'),
    path('recommendations/<int:user_id>/', RecommendationView.as_view(), name='ai-recommendations'),
]
