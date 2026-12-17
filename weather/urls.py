from django.urls import path
from . import views

app_name = "weather"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("refresh/", views.refresh, name="refresh"),
    path("api/analysis/", views.api_analysis, name="api_analysis"),
]
