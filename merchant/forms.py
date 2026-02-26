from django.forms.models import ModelForm

from base.forms import BaseForm

from .models import Merchant


class MerchantForm(BaseForm):
    class Meta:
        model = Merchant
        exclude = []