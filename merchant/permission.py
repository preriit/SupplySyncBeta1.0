from rest_framework.permissions import BasePermission
from user.choices import ADMIN


class AdminPermission(BasePermission):
    def has_permission(self, request, view):
        return request.user and not request.user.is_anonymous and request.user.permission == ADMIN
