from django.db import models
from django.contrib.contenttypes.models import ContentType
from user.models import User
from .choices import ACTIONS


# Create your models here.
class AuditLog(models.Model):
    content_type = models.ForeignKey(ContentType, on_delete=models.DO_NOTHING)
    object_id = models.BigIntegerField()
    action = models.CharField(choices=ACTIONS, max_length=20)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    merchant = models.ForeignKey('merchant.Merchant', null=True, blank=True, on_delete=models.SET_NULL)
    changes = models.JSONField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content_type.app_label + '.' + self.content_type.model + ' - ' + str(
            self.object_id) + ' ' + self.action
