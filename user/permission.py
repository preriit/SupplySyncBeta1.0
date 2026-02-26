from rest_framework.permissions import BasePermission
from . import choices

PERMISSIONS = {
    'GET': [choices.VIEWER, choices.MANAGER, choices.ADMIN],
    'PUT': [choices.MANAGER, choices.ADMIN],
    'PATCH': [choices.MANAGER, choices.ADMIN],
    'POST': [choices.MANAGER, choices.ADMIN],
    'DELETE': [choices.MANAGER, choices.ADMIN]
}


class UserMerchantPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.permission in PERMISSIONS.get(request.method, [])
