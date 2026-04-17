from django.contrib import admin
from django.urls import path, include
from oauth2_provider.views.oidc import ConnectDiscoveryInfoView, JwksInfoView, UserInfoView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('.well-known/openid-configuration', ConnectDiscoveryInfoView.as_view(), name='openid-configuration'),
    path('.well-known/jwks.json', JwksInfoView.as_view(), name='jwks'),
    path('o/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('userinfo/', UserInfoView.as_view(), name='userinfo'),
]
