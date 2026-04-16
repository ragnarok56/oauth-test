from django.contrib import admin
from django.urls import path, include
import oauth2_provider.views as oauth2_views
from django.http import JsonResponse

def userinfo(request):
    user = request.user
    return JsonResponse({
        'sub': str(user.id),
        'name': user.get_full_name() or user.username,
        'email': user.email,
        'preferred_username': user.username,
    })

urlpatterns = [
    path('admin/', admin.site.urls),
    path('o/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('userinfo/', userinfo),
]
