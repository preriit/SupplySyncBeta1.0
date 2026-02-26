from django.urls import include, path

from .views import DefaultValueViewSet

urlpatterns = [
    path('defaults/', DefaultValueViewSet.as_view(), name='tile_default_values'),
]
