from django.db.models.signals import post_save
from django.dispatch import receiver

from maps.models import Incident
from moderation.models import Review


@receiver(post_save, sender=Incident)
def queue_new_incident(sender, instance, created, raw=False, **kwargs):
    # Fixtures load reviews themselves
    if created and not raw:
        Review.objects.get_or_create(incident=instance)
