import time
from django.conf import settings
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from social_django.utils import load_strategy, load_backend
import json
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import requests

def get_backend(request):
    strategy = load_strategy(request)
    return load_backend(strategy, 'custom-oidc', redirect_uri='http://localhost:5173/callback')

def login_url(request):
    backend = get_backend(request)
    url = backend.auth_url()
    return JsonResponse({'url': url})

@csrf_exempt
def auth_callback(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        backend = get_backend(request)
        
        request.GET = request.GET.copy()
        request.GET['code'] = data.get('code')
        request.GET['state'] = data.get('state')
        
        try:
            user = complete_auth_with_retry(backend)
            if user:
                auth_login(request, user)
                return JsonResponse({'status': 'ok'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
            
        return JsonResponse({'error': 'Authentication failed'}, status=400)
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(requests.RequestException),
    reraise=True
)
def complete_auth_with_retry(backend):
    return backend.complete()

@csrf_exempt
def logout_view(request):
    auth_logout(request)
    return JsonResponse({'status': 'ok'})

def me(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        social = request.user.social_auth.get(provider='custom-oidc')
        expires_in = social.extra_data.get('expires_in', 300)
        auth_time = social.extra_data.get('auth_time', 0)
        expires_at = auth_time + expires_in
        
        return JsonResponse({
            'username': request.user.username,
            'email': request.user.email,
            'token_expires_in': int(expires_at - time.time())
        })
    except Exception:
        return JsonResponse({
            'username': request.user.username,
            'email': request.user.email,
            'social': False
        })
