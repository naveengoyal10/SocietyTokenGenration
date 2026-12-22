import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Creates or updates the production super administrator account.'

    def handle(self, *args, **options):
        User = get_user_model()
        username = os.getenv('ADMIN_USERNAME', 'admin')
        password = os.getenv('ADMIN_PASSWORD', 'Admin@2026')
        email = os.getenv('ADMIN_EMAIL', 'admin@example.com')

        user, created = User.objects.update_or_create(
            username=username,
            defaults={'email': email, 'is_staff': True, 'is_superuser': True, 'is_active': True},
        )
        user.set_password(password)
        user.save(update_fields=['password', 'email', 'is_staff', 'is_superuser', 'is_active'])

        action = 'Created' if created else 'Updated'
        self.stdout.write(self.style.SUCCESS(f'{action} administrator: {username}'))
