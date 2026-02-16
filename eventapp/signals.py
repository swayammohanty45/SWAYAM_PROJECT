from django.contrib.auth.models import User
from django.db.models.signals import post_migrate
from django.dispatch import receiver
from eventapp.models import Profile  #  import Profile 

@receiver(post_migrate)
def create_default_admins(sender, **kwargs):
    if sender.name == 'eventapp':  # run only for your app
        admins = [
            ('admin1', 'password123'),
            ('admin2', 'password456')
        ]
        for username, password in admins:
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(username=username, password=password)
                # now create or get profile and set role
                profile, created = Profile.objects.get_or_create(user=user)
                profile.role = 'admin'
                profile.save()


