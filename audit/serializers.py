from base.serializers import BaseModelSerializer
from .models import AuditLog
from rest_framework import serializers


class AuditLogSerializer(BaseModelSerializer):
    user = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = ('user', 'action', 'changes', 'created_at',)

    def get_user(self, obj):
        return obj.user.username
