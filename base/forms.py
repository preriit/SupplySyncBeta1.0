from django.forms import ModelForm

from dal.forms import forms
from dal import autocomplete, forward
from cities_light.models import Country, Region, City


class BaseForm(ModelForm):
    country = forms.ModelChoiceField(queryset=Country.objects.all(), widget=autocomplete.ModelSelect2())
    region = forms.ModelChoiceField(queryset=Region.objects.all(), widget=autocomplete.ModelSelect2(
        url='region-autocomplete', forward=[forward.Field('country')]))
    city = forms.ModelChoiceField(queryset=City.objects.all(), widget=autocomplete.ModelSelect2(
        url='city-autocomplete', forward=[forward.Field('region')]))
