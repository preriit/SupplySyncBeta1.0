from django.db import models
from django.utils import timezone
from user.models import User

from base.mixins import ModelDiffMixin
from base.middleware.request import get_ongoing_request
from base.manager import BaseModelManager
# from audit.models import Audit
from audit.mixin import AuditMixin
from django.db.models.fields.related import ManyToManyField


# Create your models here.

class BaseModel(models.Model, AuditMixin):
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, related_name="+", null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(User, on_delete=models.SET_NULL, related_name="+", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, related_name="+", null=True, blank=True)
    is_active = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, null=True, blank=True)

    objects = BaseModelManager()
    admin_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        request = get_ongoing_request()
        # if request.path.startswith('/admin'):
        #     self.hard_delete()
        # else:
        if not self.deleted_at:
            self.deleted_at = timezone.now()
            self.deleted_by = request.user
            self.save(update_fields=['deleted_at', 'deleted_by'])

    def hard_delete(self):
        super(BaseModel, self).delete()

    def save(self, *args, **kwargs):
        user = get_ongoing_request().user
        if not self.pk:
            self.created_by = user
        self.updated_by = user
        super(BaseModel, self).save(*args, **kwargs)
        self.audit_save(*args, **kwargs)

    def to_dict(self, fields=None, exclude=None):
        opts = self._meta
        data = {}
        for f in opts.concrete_fields + opts.many_to_many:
            if fields and f.name not in fields:
                continue
            if exclude and f.name in exclude:
                continue
            if isinstance(f, ManyToManyField):
                if self.pk is None:
                    data[f.name] = []
                else:
                    data[f.name] = list(f.value_from_object(self).values_list('pk', flat=True))
            elif isinstance(f, models.DateTimeField):
                if f.value_from_object(self) is not None:
                    data[f.name] = f.value_from_object(self).isoformat()
                else:
                    data[f.name] = None
            else:
                data[f.name] = f.value_from_object(self)
        return data
