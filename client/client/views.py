import time
from django.conf import settings
from django.contrib.auth import logout as auth_logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def logout_view(request):
    auth_logout(request)
    return JsonResponse({'status': 'ok'})

def me(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        social = request.user.social_auth.get(provider='custom-oidc')
        # extra_data usually stores auth_time and expires_in
        expires_in = social.extra_data.get('expires_in', 0)
        # Use refreshed_at if available, otherwise auth_time (OIDC only)
        refreshed_at = social.extra_data.get('refreshed_at', social.extra_data.get('auth_time', 0))
        expires_at = refreshed_at + expires_in
        
        return JsonResponse({
            'username': request.user.username,
            'email': request.user.email,
            'token_expires_in': int(expires_at - time.time())
        })
    except Exception:
        # User might be logged in locally but not via social auth (e.g. superuser)
        return JsonResponse({
            'username': request.user.username,
            'email': request.user.email,
            'social': False
        })
