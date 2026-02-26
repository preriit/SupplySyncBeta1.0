from django.utils import timezone

from django.db import models
from django.contrib.auth.models import AbstractUser

from base.middleware.request import get_ongoing_request
from . import choices

from django.db.models.signals import post_save
from django.dispatch import receiver


class User(AbstractUser):
    phone = models.CharField(max_length=20, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    merchant = models.ForeignKey('merchant.Merchant', on_delete=models.SET_NULL, related_name='users', null=True,
                                 blank=True)
    permission = models.CharField(choices=choices.PERMISSIONS, max_length=20, default=choices.ADMIN)

    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey('User', on_delete=models.DO_NOTHING, related_name="+", null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey('User', on_delete=models.DO_NOTHING, related_name="+", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('User', on_delete=models.DO_NOTHING, related_name="+", null=True, blank=True)
    is_active = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, null=True, blank=True)

    def __str__(self):
        if self.deleted_at:
            return super(User, self).__str__() + ' - deleted'
        return self.username

    def save(self, *args, **kwargs):
        if self.phone:
            if User.objects.filter(phone=self.phone).exclude(pk=self.pk).count():
                raise Exception("Phone number already exists")
        if self.email:
            if User.objects.filter(email=self.email).exclude(pk=self.pk).count():
                raise Exception("Email already exists")
        user = get_ongoing_request().user
        if not user.is_anonymous:
            if not self.pk:
                self.created_by = user
            self.updated_by = user
        super().save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        request = get_ongoing_request()
        # from merchant.models import Staff
        # Staff.objects.filter(user=self).delete()
        if request.path.startswith('/admin'):
            self.hard_delete()
        else:
            if not self.deleted_at:
                self.deleted_at = timezone.now()
                self.deleted_by = request.user
                self.save(update_fields=['deleted_at', 'deleted_by'])

    def hard_delete(self):
        super(User, self).delete()


@receiver(post_save, sender=User)
def update_staff(sender, instance, created, **kwargs):
    if created:
        from merchant.models import Staff
        staff = Staff.objects.filter(active=True)
        if instance.phone:
            staff = staff.filter(phone=instance.phone)
        elif instance.email:
            staff = staff.filter(email=instance.email)
        if staff.count() > 0:
            staff.update(user=instance)
            staff = staff.first()
            instance.merchant = staff.merchant
            instance.permission = staff.permission
            instance.save()
