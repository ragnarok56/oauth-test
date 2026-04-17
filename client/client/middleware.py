import time
from django.contrib.auth import logout
from django.conf import settings
from django.core.cache import cache
from social_django.utils import load_strategy, load_backend

class TokenRefreshMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            try:
                social = request.user.social_auth.get(provider='custom-oidc')
                expires_in = social.extra_data.get('expires_in', 300)
                auth_time = social.extra_data.get('auth_time', 0)
                
                buffer = getattr(settings, 'TOKEN_REFRESH_BUFFER_SECONDS', 60)

                # Check if expired or near expiry
                if auth_time + expires_in < time.time() + buffer:
                    lock_key = f"refresh_lock_{request.user.id}"
                    
                    # Try to get lock (Request A)
                    if cache.add(lock_key, 1, timeout=30):
                        try:
                            print(f"Middleware: Lock acquired for {request.user.username}, refreshing...")
                            self.refresh_social_token(request, social)
                        finally:
                            cache.delete(lock_key)
                    else:
                        # Someone else has the lock (Request B), wait and retry
                        print(f"Middleware: Refresh in progress for {request.user.username}, waiting...")
                        for _ in range(5): # retry 5 times
                            time.sleep(0.5) # wait 500ms
                            # Reload from DB to see if it's updated
                            social.refresh_from_db()
                            new_auth_time = social.extra_data.get('auth_time', 0)
                            if new_auth_time > auth_time:
                                print(f"Middleware: Refresh detected by another process for {request.user.username}.")
                                break

            except Exception as e:
                print(f"Middleware Error: {e}")

        response = self.get_response(request)
        return response

    def refresh_social_token(self, request, social):
        strategy = load_strategy(request)
        backend = load_backend(strategy, 'custom-oidc', redirect_uri=None)

        try:
            # social-auth refresh_token updates extra_data automatically
            social.refresh_token(strategy)
            # Update auth_time to current timestamp to track latest refresh
            social.extra_data['auth_time'] = int(time.time())
            social.save()
            print("Middleware: Token refreshed successfully.")
        except Exception as refresh_err:
            print(f"Middleware: Refresh failed: {refresh_err}")
            logout(request)
