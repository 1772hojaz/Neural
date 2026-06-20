from django.urls import path
from . import views

urlpatterns = [
    path('run/<str:patient_id>/', views.run_assessment, name='run-assessment'),
    path('results/<int:assessment_id>/', views.assessment_results, name='assessment-results'),
    path('history/<str:patient_id>/', views.assessment_history, name='assessment-history'),
    path('analyze-facial/', views.analyze_facial_symmetry, name='analyze-facial'),
]
