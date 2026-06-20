from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile_on_save(sender, instance, created, **kwargs):
    if not created:
        return
    if instance.role == 'DISTRIBUTOR':
        from distributors.models import DistributorProfile
        DistributorProfile.objects.get_or_create(user=instance)
    elif instance.role == 'CUSTOMER':
        from customers.models import CustomerProfile
        CustomerProfile.objects.get_or_create(user=instance)
