from django.utils.translation import gettext_lazy as _

APPLICATION_TYPE = (
    ('WALL', _('WALL')),
    ('FLOOR', _('FLOOR')),
)

SURFACE_TYPE = (
    ('GLOSSY', _('GLOSSY')),
    ('MATT', _('MATT')),
    ('SUGAR', _('SUGAR')),
    ('HIGH GLOSS', _('HIGH GLOSS')),
    ('RUSTIC', _('RUSTIC')),
)

BODY_TYPE = (
    ('VITRIFIED', _('VITRIFIED')),
    ('CERAMIC', _('CERAMIC')),
)

QUALITY = (
    ('PREMIUM', _('PREMIUM')),
    ('STANDARD', _('STANDARD')),
    ('COMMERCIAL', _('COMMERCIAL')),
)

MAKE_TYPE = (
    ('Double Charge', _('Double Charge')),
    ('GVT', _('GVT')),
    ('Nano', _('Nano')),
    ('Ceramic', _('Ceramic'))
)
