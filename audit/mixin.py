import datetime

from django.forms.models import model_to_dict
from django.contrib.contenttypes.models import ContentType

from base.middleware.request import get_ongoing_request
from .models import AuditLog

IGNORE_FIELDS = ('updated_at', 'created_at', 'deleted_at', 'updated_by', 'created_by', 'deleted_by')


class AuditMixin(object):
    """
    A model mixin that tracks model fields' values and provide some useful api
    to know what fields have been changed.
    """

    def __init__(self, *args, **kwargs):
        super(AuditMixin, self).__init__(*args, **kwargs)
        self.__initial = self.to_dict(exclude=IGNORE_FIELDS)

    @property
    def diff(self):
        d1 = self.__initial
        d2 = self.to_dict(exclude=IGNORE_FIELDS)
        diffs = {}
        for k, v in d1.items():
            new, old = d2[k], v
            if v != d2[k]:
                diffs[k] = {'from': old, 'to': new}
        return diffs

    @property
    def has_changed(self):
        return bool(self.diff)

    @property
    def changed_fields(self):
        return self.diff.keys()

    def get_field_diff(self, field_name):
        """
        Returns a diff for field if it's changed and None otherwise.
        """
        return self.diff.get(field_name, None)

    def audit_save(self, *args, **kwargs):
        """
        Saves model and set initial state.
        """
        changes = self.diff
        if not changes:
            return
        user = get_ongoing_request().user
        content_type = ContentType.objects.get(app_label=self._meta.app_label, model=self._meta.object_name.lower())
        object_id = self.pk
        merchant = user.merchant
        action = 'update'
        if not self.__initial.get('id'):
            action = 'create'
        AuditLog.objects.create(content_type=content_type, object_id=object_id, action=action, user=user,
                                merchant=merchant, changes=changes)

    # @property
    # def _dict(self):
    #     return model_to_dict(self, fields=[field.name for field in
    #                                        self._meta.fields])
