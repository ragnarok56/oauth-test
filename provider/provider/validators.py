from oauth2_provider.oauth2_validators import OAuth2Validator

class CustomOAuth2Validator(OAuth2Validator):
    def get_userinfo_claims(self, request):
        claims = super().get_userinfo_claims(request)
        user = request.user
        claims.update({
            'sub': str(user.pk),
            'name': user.get_full_name() or user.username,
            'preferred_username': user.username,
            'email': user.email,
        })
        return claims
