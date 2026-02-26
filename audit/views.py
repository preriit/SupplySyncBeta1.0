from django.shortcuts import render

from .models import AuditLog
from django.contrib.contenttypes.models import ContentType
from .serializers import AuditLogSerializer
from rest_framework import viewsets


# Create your views here.

class AuditLogViewSet(viewsets.ModelViewSet):
    queryset = AuditLog.objects.all().order_by('-created_at')
    serializer_class = AuditLogSerializer
    http_method_names = ['get']

    def get_queryset(self):
        merchant = self.request.user.merchant
        app_label = self.request.GET['app_label']
        model = self.request.GET['model']
        object_id = self.request.GET['object_id']
        content_type = ContentType.objects.get(app_label=app_label, model=model)
        return AuditLog.objects.filter(merchant=merchant, content_type=content_type, object_id=object_id,
                                       action='update').order_by('-created_at')