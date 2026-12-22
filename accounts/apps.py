from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        from django.contrib.auth.models import User
        from django.db.models.signals import post_save

        from .models import UserProfile

        def create_profile(sender, instance, created, **kwargs):
            if created:
                role = UserProfile.Role.SUPER_ADMIN if instance.is_superuser else UserProfile.Role.COMMITTEE
                UserProfile.objects.create(user=instance, role=role)

        post_save.connect(create_profile, sender=User, dispatch_uid='accounts_create_profile')
