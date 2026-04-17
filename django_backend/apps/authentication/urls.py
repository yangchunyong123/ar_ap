from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('user-info/', views.user_info_view, name='user-info'),
    path('change-password/', views.change_password_view, name='change-password'),
    path('refresh-token/', views.refresh_token_view, name='refresh-token'),
]
