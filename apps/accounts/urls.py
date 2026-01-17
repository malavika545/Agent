from django.urls import path
from . import views

urlpatterns = [
    # Public endpoints (no auth required)
    path('register', views.register),
    path('login', views.login),
    path('token/refresh', views.refresh_token),
    
    # Protected endpoints (auth required)
    path('logout', views.logout),
    path('me', views.get_current_user),
    path('users/<int:user_id>', views.get_user),
    path('users/<int:user_id>/update', views.update_user),
    path('users/<int:user_id>/delete', views.delete_user),
]