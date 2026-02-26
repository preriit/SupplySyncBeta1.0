from django.contrib import admin
from .models import Product, Category, Image, MakeType, ApplicationType, SurfaceType, BodyType, Quality, \
    Size, LinkedProduct, ProductQuantityLog
from base.admin import BaseAdmin, BaseTabularInline


# Register your models here.

class ImageStackedInline(BaseTabularInline):
    model = Image
    extra = 0


class LinkedProductInline(BaseTabularInline):
    model = LinkedProduct
    fk_name = 'parent_product'
    extra = 0


class ProductAdmin(BaseAdmin):
    model = Product
    inlines = [ImageStackedInline, LinkedProductInline]


admin.site.register(MakeType, BaseAdmin)
admin.site.register(ApplicationType, BaseAdmin)
admin.site.register(BodyType, BaseAdmin)
admin.site.register(SurfaceType, BaseAdmin)
admin.site.register(Quality, BaseAdmin)
admin.site.register(Size, BaseAdmin)
admin.site.register(Category, BaseAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(LinkedProduct, BaseAdmin)
admin.site.register(ProductQuantityLog)
