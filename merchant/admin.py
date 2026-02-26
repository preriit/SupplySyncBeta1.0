from django.contrib import admin

from .models import Merchant, Brand, Staff
from base.admin import BaseAdmin
from .forms import MerchantForm


# Register your models here.

class MerchantAdmin(BaseAdmin):
    form = MerchantForm

    class Media:
        js = ['assets/js/autocomplete.js']


class MerchantStaffAdmin(BaseAdmin):
    model = Staff


admin.site.register(Merchant, MerchantAdmin)
admin.site.register(Brand)
admin.site.register(Staff, MerchantStaffAdmin)
