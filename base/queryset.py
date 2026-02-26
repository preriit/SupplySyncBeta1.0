from django.db import models


class BaseQuerySet(models.query.QuerySet):

    def delete(self):
        for instance in self:
            instance.delete()
