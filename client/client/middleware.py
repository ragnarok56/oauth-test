import time
from django.contrib.auth import logout
from django.conf import settings
from django.core.cache import cache
from social_django.utils import load_strategy, load_backend
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, retry_if_result
import requests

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
                        # Someone else has the lock (Request B), wait using tenacity
                        print(f"Middleware: Refresh in progress for {request.user.username}, waiting with tenacity backoff...")
                        self.wait_for_refresh(social, auth_time)

            except Exception as e:
                print(f"Middleware Error: {e}")

        response = self.get_response(request)
        return response

    @retry(
        stop=stop_after_attempt(6),
        wait=wait_exponential(multiplier=0.1, min=0.1, max=4),
        retry=retry_if_result(lambda res: res is False)
    )
    def wait_for_refresh(self, social, old_auth_time):
        social.refresh_from_db()
        found_update = social.extra_data.get('auth_time', 0) > old_auth_time
        if found_update:
            print(f"Middleware: Refresh detected for {social.user.username} via wait_for_refresh.")
        return found_update

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(requests.RequestException),
        reraise=True
    )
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
            if isinstance(refresh_err, requests.RequestException):
                print(f"Middleware: Refresh connection error, retrying... {refresh_err}")
                raise refresh_err
            
            print(f"Middleware: Refresh failed (critical): {refresh_err}")
            logout(request)
