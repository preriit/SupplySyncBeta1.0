from base.serializers import BaseModelSerializer, BaseWritableNestedModelSerializer
from .models import Size, Category, Product, Image, LinkedProduct, MakeType, ProductQuantityLog
from rest_framework import serializers


class DefaultCategorySerializer(BaseModelSerializer):
    size = serializers.ReadOnlyField()
    make_type = serializers.PrimaryKeyRelatedField(queryset=MakeType.objects.all())

    class Meta:
        model = Size
        fields = ('id', 'size', 'make_type')

    def get_make_type(self, obj):
        if obj.make_type:
            return obj.make_type.type
        return None


class CategorySerializer(BaseModelSerializer):
    coverage_per_piece_in_sqft = serializers.ReadOnlyField()
    coverage_per_piece_in_sqm = serializers.ReadOnlyField()

    class Meta:
        model = Category
        fields = '__all__'


class ImageSerializer(BaseModelSerializer):
    class Meta:
        model = Image
        fields = ('id', 'image', 'ordering', 'is_primary')


class LinkedProductSerializer(BaseModelSerializer):
    name = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    packing_per_box = serializers.SerializerMethodField()
    category = serializers.SerializerMethodField()

    class Meta:
        model = LinkedProduct
        fields = ('id', 'linked_product', 'name', 'image', 'packing_per_box', 'category')

    def get_name(self, obj):
        return obj.linked_product.name

    def get_image(self, obj):
        try:
            image = Image.objects.get(product=obj.linked_product, is_primary=True)
            return image.image
        except:
            return None

    def get_packing_per_box(self, obj):
        return obj.linked_product.packing_per_box

    def get_category(self, obj):
        return obj.linked_product.category.id


class ProductSerializer(BaseWritableNestedModelSerializer):
    coverage_per_piece_in_sqft = serializers.ReadOnlyField()
    coverage_per_piece_in_sqm = serializers.ReadOnlyField()
    coverage_in_sqft = serializers.ReadOnlyField()
    coverage_in_sqm = serializers.ReadOnlyField()
    tile_images = ImageSerializer(many=True, partial=True, allow_null=True)
    linked_products = LinkedProductSerializer(many=True, partial=True, allow_null=True, default=[])

    class Meta:
        model = Product
        fields = '__all__'

    @staticmethod
    def setup_eager_loading(queryset):
        return queryset.prefetch_related('tile_images').prefetch_related('linked_products')


class ProductQuantityLogSerializer(BaseModelSerializer):
    created_by = serializers.SerializerMethodField()

    class Meta:
        model = ProductQuantityLog
        fields = ('quantity', 'created_by', 'created_at')

    def get_created_by(self, obj):
        return obj.created_by.username
