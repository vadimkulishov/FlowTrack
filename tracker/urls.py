from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.dashboard, name="dashboard"),
    path('start/', views.start_session, name="start_session"),
    path('accounts/', include('django.contrib.auth.urls')),
    path('end/<int:session_id>/', views.end_session, name="end_session"),
]