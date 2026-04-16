from social_core.backends.open_id_connect import OpenIdConnectAuth

class CustomOIDCBackend(OpenIdConnectAuth):
    name = 'custom-oidc'
    DEFAULT_SCOPE = ['openid', 'profile', 'email']
    
    @property
    def OIDC_ENDPOINT(self):
        return self.setting('OIDC_ENDPOINT')

    def get_user_details(self, response):
        return {
            'username': response.get('preferred_username'),
            'email': response.get('email'),
            'fullname': response.get('name'),
        }
