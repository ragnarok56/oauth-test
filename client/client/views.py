import requests
from django.conf import settings
from django.contrib.auth import login as auth_login
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import time

PROVIDER_TOKEN_URL = f"{settings.SOCIAL_AUTH_CUSTOM_OIDC_OIDC_ENDPOINT}/o/token/"
PROVIDER_USERINFO_URL = f"{settings.SOCIAL_AUTH_CUSTOM_OIDC_OIDC_ENDPOINT}/userinfo/"

@csrf_exempt
def auth_callback(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        code = data.get('code')
        
        # Exchange code for token
        response = requests.post(PROVIDER_TOKEN_URL, data={
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': 'http://localhost:5173/callback',
            'client_id': settings.SOCIAL_AUTH_CUSTOM_OIDC_KEY,
            'client_secret': settings.SOCIAL_AUTH_CUSTOM_OIDC_SECRET,
        })
        
        if response.status_code != 200:
            return JsonResponse({'error': 'Failed to exchange code', 'details': response.text}, status=400)
        
        tokens = response.json()
        access_token = tokens.get('access_token')
        refresh_token = tokens.get('refresh_token')
        expires_in = tokens.get('expires_in')
        
        # Get user info
        user_info_resp = requests.get(PROVIDER_USERINFO_URL, headers={
            'Authorization': f'Bearer {access_token}'
        })
        user_info = user_info_resp.json()
        
        # Create or get user
        username = user_info.get('preferred_username')
        email = user_info.get('email')
        user, created = User.objects.get_or_create(username=username, defaults={'email': email})
        
        # Log user in
        auth_login(request, user)
        
        # Store tokens in session
        request.session['access_token'] = access_token
        request.session['refresh_token'] = refresh_token
        request.session['token_expires_at'] = time.time() + expires_in
        
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def refresh_access_token(request):
    refresh_token = request.session.get('refresh_token')
    if not refresh_token:
        return None
    
    response = requests.post(PROVIDER_TOKEN_URL, data={
        'grant_type': 'refresh_token',
        'refresh_token': refresh_token,
        'client_id': settings.SOCIAL_AUTH_CUSTOM_OIDC_KEY,
        'client_secret': settings.SOCIAL_AUTH_CUSTOM_OIDC_SECRET,
    })
    
    if response.status_code == 200:
        tokens = response.json()
        request.session['access_token'] = tokens.get('access_token')
        request.session['refresh_token'] = tokens.get('refresh_token', refresh_token)
        request.session['token_expires_at'] = time.time() + tokens.get('expires_in')
        return tokens.get('access_token')
    return None

from django.contrib.auth import logout as auth_logout

@csrf_exempt
def logout_view(request):
    auth_logout(request)
    return JsonResponse({'status': 'ok'})

from urllib.parse import urlencode

def login_url(request):
    params = {
        'response_type': 'code',
        'client_id': settings.SOCIAL_AUTH_CUSTOM_OIDC_KEY,
        'redirect_uri': 'http://localhost:5173/callback',
        'scope': 'openid profile email',
        'state': 'random_state',
    }
    auth_url = f"{settings.SOCIAL_AUTH_CUSTOM_OIDC_OIDC_ENDPOINT}/o/authorize/?{urlencode(params)}"
    return JsonResponse({'url': auth_url})

def me(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    return JsonResponse({
        'username': request.user.username,
        'email': request.user.email,
        'token_expires_in': int(request.session.get('token_expires_at', 0) - time.time())
    })
