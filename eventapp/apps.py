from django.apps import AppConfig
from django.db.models.signals import post_migrate


def create_default_admins(sender, **kwargs):
    from django.contrib.auth.models import User  #moved inside
    admins = [
        ("admin1", "password123"),
        ("admin2", "password456"),
    ]
    for username, password in admins:
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(username=username, password=password)
            user.save()
            # assign admin role
            user.refresh_from_db()
            user.profile.role = 'admin'
            user.profile.save()


class EventappConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "eventapp"

    def ready(self):
        post_migrate.connect(create_default_admins, sender=self)

