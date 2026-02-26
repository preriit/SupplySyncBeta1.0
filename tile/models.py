from django.db import models
from base.models import BaseModel
from merchant.models import Merchant
from django.db.models import F, Q
from base.manager import BaseModelManager
from django.db import transaction

from .choices import APPLICATION_TYPE, SURFACE_TYPE, BODY_TYPE, QUALITY, MAKE_TYPE


class BodyType(BaseModel):
    type = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.type

    def save(self, *args, **kwargs):
        self.type = str(self.type).upper()
        super(BodyType, self).save(*args, **kwargs)


class MakeType(BaseModel):
    type = models.CharField(max_length=100, unique=True)
    body_type = models.ForeignKey(BodyType, on_delete=models.DO_NOTHING, null=True, blank=True)

    def __str__(self):
        return self.type

    def save(self, *args, **kwargs):
        self.type = str(self.type).upper()
        super(MakeType, self).save(*args, **kwargs)


class SurfaceType(BaseModel):
    type = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.type

    def save(self, *args, **kwargs):
        self.type = str(self.type).upper()
        super(SurfaceType, self).save(*args, **kwargs)


class ApplicationType(BaseModel):
    type = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.type

    def save(self, *args, **kwargs):
        self.type = str(self.type).upper()
        super(ApplicationType, self).save(*args, **kwargs)


class Quality(BaseModel):
    type = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Qualities"

    def __str__(self):
        return self.type

    def save(self, *args, **kwargs):
        self.type = str(self.type).upper()
        super(Quality, self).save(*args, **kwargs)


class Size(BaseModel):
    height_in_inches = models.PositiveIntegerField()
    width_in_inches = models.PositiveIntegerField()
    height_in_mm = models.PositiveIntegerField()
    width_in_mm = models.PositiveIntegerField()
    default_packing_per_box = models.PositiveIntegerField(null=True, blank=True)
    application_type = models.ForeignKey(ApplicationType, on_delete=models.DO_NOTHING, null=True, blank=True)
    body_type = models.ForeignKey(BodyType, on_delete=models.DO_NOTHING, null=True, blank=True)
    quality = models.ForeignKey(Quality, on_delete=models.DO_NOTHING, null=True, blank=True)

    @property
    def size(self):
        return str(self.height_in_inches) + ' x ' + str(self.width_in_inches)

    @property
    def name(self):
        return self.size

    @property
    def coverage_per_piece_in_sqft(self):
        return round((self.height_in_inches * self.width_in_inches) / 144, 2)

    @property
    def coverage_per_piece_in_sqm(self):
        return round((self.height_in_mm * self.width_in_mm) / (1000 * 1000), 2)

    def __str__(self):
        return self.name


class Category(BaseModel):
    merchant = models.ForeignKey(Merchant, on_delete=models.DO_NOTHING, related_name='tile_categories', db_index=True)
    name = models.CharField(max_length=255)
    height_in_inches = models.PositiveIntegerField()
    width_in_inches = models.PositiveIntegerField()
    height_in_mm = models.PositiveIntegerField()
    width_in_mm = models.PositiveIntegerField()
    default_packing_per_box = models.PositiveIntegerField(null=True, blank=True)
    make_type = models.ForeignKey(MakeType, on_delete=models.DO_NOTHING, null=True, blank=True)
    application_type = models.ForeignKey(ApplicationType, on_delete=models.DO_NOTHING, null=True, blank=True)
    body_type = models.ForeignKey(BodyType, on_delete=models.DO_NOTHING, null=True, blank=True)
    quality = models.ForeignKey(Quality, on_delete=models.DO_NOTHING, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

    @property
    def coverage_per_piece_in_sqft(self):
        return round((self.height_in_inches * self.width_in_inches) / 144, 2)

    @property
    def coverage_per_piece_in_sqm(self):
        return round((self.height_in_mm * self.width_in_mm) / (1000 * 1000), 2)

    def delete(self, using=None, keep_parents=False):
        self.tile_products.all().delete()
        super(Category, self).delete(using, keep_parents)

    def save(self, *args, **kwargs):
        if not (kwargs.get('update_fields') and 'deleted_at' in kwargs['update_fields']):
            categories = Category.objects.filter(
                merchant=self.merchant, make_type=self.make_type, height_in_inches=self.height_in_inches,
                width_in_inches=self.width_in_inches).exclude(id=self.id).count()
            if categories:
                raise Exception("Category Already Exists")
        super(Category, self).save(*args, **kwargs)


class Product(BaseModel):
    merchant = models.ForeignKey(Merchant, on_delete=models.DO_NOTHING, related_name='tile_products')
    name = models.CharField(max_length=255)
    category = models.ForeignKey(Category, related_name='tile_products', on_delete=models.DO_NOTHING, db_index=True)
    packing_per_box = models.PositiveIntegerField(null=True, blank=True)
    brand = models.CharField(max_length=255)
    make_type = models.ForeignKey(MakeType, on_delete=models.DO_NOTHING, null=True, blank=True)
    application_type = models.ForeignKey(ApplicationType, on_delete=models.DO_NOTHING)
    body_type = models.ForeignKey(BodyType, on_delete=models.DO_NOTHING)
    quality = models.ForeignKey(Quality, on_delete=models.DO_NOTHING)
    surface_type = models.ForeignKey(SurfaceType, on_delete=models.DO_NOTHING)
    height_in_inches = models.PositiveIntegerField()
    width_in_inches = models.PositiveIntegerField()
    height_in_mm = models.PositiveIntegerField()
    width_in_mm = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

    @property
    def coverage_per_piece_in_sqft(self):
        return round((self.height_in_inches * self.width_in_inches) / 144, 2)

    @property
    def coverage_per_piece_in_sqm(self):
        return round((self.height_in_mm * self.width_in_mm) / (1000 * 1000), 2)

    @property
    def coverage_in_sqft(self):
        return round((self.coverage_per_piece_in_sqft * self.packing_per_box), 2)

    @property
    def coverage_in_sqm(self):
        return round((self.coverage_per_piece_in_sqm * self.packing_per_box), 2)

    def save(self, *args, **kwargs):
        if not self.id:
            if self.name.upper() in [x.upper() for x in
                                     self.category.tile_products.all().values_list('name', flat=True)]:
                raise Exception("A Product with this name already exists")
            quantity = self.quantity
        else:
            if self.name.upper() in [x.upper() for x in
                                     self.category.tile_products.all().exclude(id=self.id).values_list('name',
                                                                                                       flat=True)]:
                raise Exception("A Product with this name already exists")
            prev_product = Product.objects.get(id=self.id)
            quantity = self.quantity - prev_product.quantity

        if not self.application_type:
            self.application_type = self.category.application_type
        if not self.body_type:
            self.body_type = self.category.body_type
        if not self.quality:
            self.quality = self.category.quality
        self.height_in_inches = self.category.height_in_inches
        self.width_in_inches = self.category.width_in_inches
        self.height_in_mm = self.category.height_in_mm
        self.width_in_mm = self.category.width_in_mm
        self.make_type = self.category.make_type
        self.brand = self.brand.upper()
        self.name = self.name.upper()
        super(Product, self).save(*args, **kwargs)
        if self.quantity != quantity:
            ProductQuantityLog.objects.create(product=self, quantity=quantity)


class ProductQuantityLog(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()

    def __str__(self):
        return self.product.name + ' - ' + str(self.quantity)


class Image(BaseModel):
    ordering = models.PositiveIntegerField()
    product = models.ForeignKey(Product, related_name='tile_images', on_delete=models.DO_NOTHING, db_index=True)
    image = models.CharField(max_length=512)
    is_primary = models.BooleanField(default=False)

    def reorder(self, images):
        max_img = images.exclude(pk=self.pk).last()
        max_img_order = 0
        if max_img:
            max_img_order = max_img.ordering
        if self.ordering > max_img_order or not self.ordering:
            self.ordering = max_img_order + 1
        else:
            images.filter(ordering__gte=self.ordering).update(ordering=F('ordering') + 1)

    def save(self, *args, **kwargs):
        images = Image.objects.filter(product=self.product).order_by('ordering')
        self.reorder(images)
        if self.is_primary:
            images.update(is_primary=False)
        else:
            mark_primary = True
            for image in images:
                if image.is_primary:
                    mark_primary = False
            self.is_primary = mark_primary
        super(Image, self).save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        super(Image, self).delete(using, keep_parents)
        if self.is_primary:
            img = Image.objects.filter(product=self.product).order_by('ordering').first()
            img.is_primary = True
            img.save()

    def __str__(self):
        return self.product.name + " - image " + str(self.ordering)


class LinkedProduct(BaseModel):
    parent_product = models.ForeignKey(Product, related_name='linked_products', on_delete=models.DO_NOTHING,
                                       db_index=True)
    linked_product = models.ForeignKey(Product, on_delete=models.DO_NOTHING)

    def __str__(self):
        return self.parent_product.name

    def save(self, *args, **kwargs):
        if not (kwargs.get('update_fields') and 'deleted_at' in kwargs['update_fields']):
            if self.parent_product.id == self.linked_product.id:
                raise Exception("You cannot link a product to itself")
            if self.linked_product.id in self.parent_product.linked_products.all().values_list('linked_product',
                                                                                               flat=True):
                raise Exception("Already linked to the product")
        super(LinkedProduct, self).save(*args, **kwargs)
