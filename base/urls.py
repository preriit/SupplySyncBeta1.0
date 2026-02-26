from django.urls import include, path

from .autocomplete import RegionView, CityView, CountryView, RegionAutocomplete, CityAutoComplete
from .views import upload_image

urlpatterns = [
    path('countries/', CountryView.as_view({'get': 'list'}), name='country'),
    path('regions/', RegionView.as_view({'get': 'list'}), name='region'),
    path('cities/', CityView.as_view({'get': 'list'}), name='city'),
    path('region-autocomplete/', RegionAutocomplete.as_view(), name='region-autocomplete'),
    path('city-autocomplete/', CityAutoComplete.as_view(), name='city-autocomplete'),
    path('images/upload/', upload_image, name='upload-image')
]
