from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from oauth2_provider.models import Application

class Command(BaseCommand):
    help = 'Setup initial OAuth data'

    def handle(self, *args, **kwargs):
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'adminpass')
            self.stdout.write(self.style.SUCCESS('Superuser created'))

        # Create test user
        if not User.objects.filter(username='testuser').exists():
            User.objects.create_user('testuser', 'test@example.com', 'testpass')
            self.stdout.write(self.style.SUCCESS('Test user created'))

        # Create OAuth Application
        if not Application.objects.filter(client_id='client-id').exists():
            Application.objects.create(
                client_id='client-id',
                client_secret='client-secret',
                client_type=Application.CLIENT_CONFIDENTIAL,
                authorization_grant_type=Application.GRANT_AUTHORIZATION_CODE,
                redirect_uris='http://localhost:8001/auth/complete/custom-oidc/',
                name='React UI Client',
                user=User.objects.get(username='admin'),
                skip_authorization=True, # For smoother demo
                algorithm='RS256',
            )
            self.stdout.write(self.style.SUCCESS('OAuth Application created'))
