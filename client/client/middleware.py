import time
from django.contrib.auth import logout
from .views import refresh_access_token

class TokenRefreshMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            expires_at = request.session.get('token_expires_at', 0)
            # If token expires in less than 60 seconds, refresh it
            if expires_at and time.time() > expires_at - 60:
                print(f"Middleware: Token near expiry for {request.user.username}, refreshing...")
                new_token = refresh_access_token(request)
                if not new_token:
                    print("Middleware: Refresh failed, logging out.")
                    logout(request)
        
        response = self.get_response(request)
        return response
