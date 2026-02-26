from django.utils.translation import gettext_lazy as _

ADMIN = 'Admin'
MANAGER = 'Manager'
VIEWER = 'Viewer'

PERMISSIONS = (
    (_(ADMIN), ADMIN),
    (_(MANAGER), MANAGER),
    (_(VIEWER), VIEWER)
)
