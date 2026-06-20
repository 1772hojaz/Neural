from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('patients/', views.patient_list, name='patient-list'),
    path('patients/create/', views.patient_create, name='patient-create'),
    path('patients/<str:patient_id>/', views.patient_detail, name='patient-detail'),
    path('patients/<str:patient_id>/edit/', views.patient_update, name='patient-update'),
]
