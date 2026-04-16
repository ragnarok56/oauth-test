from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/login-url/', views.login_url),
    path('auth/callback/', views.auth_callback),
    path('me/', views.me),
    path('logout/', views.logout_view),
]
