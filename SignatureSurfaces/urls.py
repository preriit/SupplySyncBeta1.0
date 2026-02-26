"""digibrew URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static

from rest_framework import routers
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from user import urls as user_urls
from merchant import views as merchant_views
from tile import urls as tile_urls
from tile import views as tile_views
from audit import views as audit_views

from rest_framework.decorators import permission_classes, authentication_classes
from rest_framework.permissions import AllowAny

router = routers.DefaultRouter()
router.register(r'merchants', merchant_views.MerchantViewSet)
router.register(r'merchant/staffs', merchant_views.StaffViewSet)
router.register(r'brands', merchant_views.BrandViewSet)
router.register('tiles/products/log', tile_views.ProductQuantityLogViewset)
router.register('tiles/products', tile_views.ProductViewSet)
# router.register('tiles/categories/default', tile_views.DefaultCategoryViewSet)
router.register('tiles/categories', tile_views.CategoryViewSet)
# router.register('tiles/images', tile_views.ImageViewSet)
router.register('audit', audit_views.AuditLogViewSet)

urlpatterns = [
                  path('admin/', admin.site.urls),
                  path('user/', include(user_urls)),
                  # path('merchants/', include(merchant_urls)),
                  path('tiles/', include(tile_urls)),
                  path('', include(router.urls)),
                  path('', include('base.urls')),
                  path('token/refresh/',
                       authentication_classes([])(permission_classes([AllowAny])(TokenRefreshView)).as_view(),
                       name='token_refresh'),
                  path('api-auth/', include('rest_framework.urls')),
                  path('auth/', include('drf_social_oauth2.urls', namespace='drf')),
              ] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
