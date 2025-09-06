from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Signal to perform actions after a user is created
    """
    if created:
        # You can add any post-creation logic here
        pass