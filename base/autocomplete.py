from dal import autocomplete
from rest_framework import viewsets
from rest_framework.response import Response

from cities_light.models import City, Region, Country


class CountryView(viewsets.GenericViewSet):

    def list(self, request, *args, **kwargs):
        countries = Country.objects.all().values('id', 'name')
        return Response(countries)


class RegionView(viewsets.GenericViewSet):

    def list(self, request, *args, **kwargs):
        regions = Region.objects.filter(country_id=request.GET['country_id']).values('id', 'name')
        return Response(regions)


class CityView(viewsets.GenericViewSet):

    def list(self, request, *args, **kwargs):
        cities = City.objects.filter(region_id=request.GET['region_id']).values('id', 'name_ascii')
        return Response(cities)


class RegionAutocomplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return not Region.objects.none()

        qs = Region.objects.filter(name__icontains=self.q)

        country = self.forwarded.get('country', None)

        if country:
            return qs.filter(country=country)

        return qs


class CityAutoComplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return not Region.objects.none()

        qs = City.objects.filter(name_ascii__icontains=self.q)

        region = self.forwarded.get('region', None)

        if region:
            return qs.filter(region=region)

        return qs
