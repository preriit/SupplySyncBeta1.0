from django.db import models

from .queryset import BaseQuerySet


# First, define the Manager subclass.
class BaseModelManager(models.Manager):
    def __init__(self, *args, **kwargs):
        super(BaseModelManager, self).__init__(*args, **kwargs)

    def get_queryset(self):
        return BaseQuerySet(self.model, using=self._db).filter(deleted_at=None, is_active=True)
        # return super().get_queryset().filter(deleted_at=None)

    def by_merchant(self, merchant):
        return self.get_queryset().filter(merchant=merchant)
