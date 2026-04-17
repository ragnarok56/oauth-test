from social_core.backends.open_id_connect import OpenIdConnectAuth
from social_core.backends.oauth import BaseOAuth2PKCE

class CustomOIDCBackend(BaseOAuth2PKCE, OpenIdConnectAuth):
    name = 'custom-oidc'
    DEFAULT_SCOPE = ['openid', 'profile', 'email']
    EXTRA_DATA = OpenIdConnectAuth.EXTRA_DATA + [
        ('expires_in', 'expires_in'),
    ]
    
    def oidc_endpoint(self):
        return self.setting('OIDC_ENDPOINT')

    def get_user_details(self, response):
        return {
            'username': response.get('preferred_username'),
            'email': response.get('email'),
            'fullname': response.get('name'),
        }

    def user_data(self, access_token, *args, **kwargs):
        return self.get_json(
            f"{self.oidc_endpoint()}/userinfo/",
            headers={'Authorization': f'Bearer {access_token}'}
        )
