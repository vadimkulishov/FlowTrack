from django.urls import path, include
from . import views

urlpatterns = [
    path('register/', views.register, name="register"),
    path('verify-email/', views.verify_email, name="verify_email_base"),
    path('verify-email/<str:email>/', views.verify_email, name="verify_email"),
    path('create-account/<str:email>/', views.create_account, name="create_account"),
    path('', views.dashboard, name="dashboard"),
    path('start/', views.start_session, name="start_session"),
    path('accounts/', include('django.contrib.auth.urls')),
    path('end/<int:session_id>/', views.end_session, name="end_session"),
]