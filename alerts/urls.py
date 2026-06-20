from django.urls import path
from . import views

urlpatterns = [
    path('', views.alert_list, name='alert-list'),
    path('<int:alert_id>/', views.alert_detail, name='alert-detail'),
    path('<int:alert_id>/acknowledge/', views.acknowledge_alert, name='acknowledge-alert'),
]
