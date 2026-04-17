import time
from django.contrib.auth import logout
from django.conf import settings
from social_django.utils import load_strategy, load_backend

class TokenRefreshMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            try:
                social = request.user.social_auth.get(provider='custom-oidc')
                
                # extra_data contains 'expires_in' and 'auth_time'
                expires_in = social.extra_data.get('expires_in', 300)
                # Use refreshed_at if available, otherwise auth_time (OIDC only)
                refreshed_at = social.extra_data.get('refreshed_at', social.extra_data.get('auth_time', 0))
                
                buffer = getattr(settings, 'TOKEN_REFRESH_BUFFER_SECONDS', 60)
                
                # print(f"Middleware: {request.user.username} expires_in={expires_in}, refreshed_at={refreshed_at}, now={int(time.time())}, buffer={buffer}")

                # Check if expired or near expiry
                if refreshed_at + expires_in < time.time() + buffer:
                    print(f"Middleware: Token near expiry for {request.user.username}, refreshing using social-auth...")
                    self.refresh_social_token(request, social)

            except Exception as e:
                # If no social auth or refresh fails
                print(f"Middleware Error: {e}")

        response = self.get_response(request)
        return response

    def refresh_social_token(self, request, social):
        strategy = load_strategy(request)
        backend = load_backend(strategy, 'custom-oidc', redirect_uri=None)

        try:
            # social-auth refresh_token updates extra_data automatically
            social.refresh_token(strategy)
            # Update our custom anchor point
            social.extra_data['refreshed_at'] = int(time.time())
            social.save()
            print("Middleware: Token refreshed successfully.")
        except Exception as refresh_err:
            print(f"Middleware: Refresh failed: {refresh_err}")
            logout(request)
