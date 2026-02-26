from django.urls import include, path

from .views import MerchantViewSet

urlpatterns = [
    path('', MerchantViewSet.as_view({'post': 'create', }), name='merchant'),
    path('{pk}', MerchantViewSet.as_view({'get': 'retrieve'}), name='merchant'),
    path('', MerchantViewSet.as_view({'post': 'create', 'patch': 'partial_update', 'get': 'retrieve'}),
         name='merchant'),
]
