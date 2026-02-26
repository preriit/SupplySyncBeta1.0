# Create your views here.
from rest_framework import viewsets
from rest_framework import permissions
from .serializers import ProductSerializer, CategorySerializer, ImageSerializer, DefaultCategorySerializer, \
    ProductQuantityLogSerializer
import django_filters.rest_framework
from rest_framework import filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import F
from rest_framework import status
from django.core.cache import cache
from base.views import BaseModelViewSet

from .models import Product, Size, MakeType, Category, Image, ApplicationType, BodyType, SurfaceType, Quality, \
    ProductQuantityLog


class ProductViewSet(BaseModelViewSet):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = (
        'make_type', 'surface_type', 'body_type', 'application_type', 'brand', 'quality', 'packing_per_box',)
    search_fields = ['name', ]

    def paginate_queryset(self, queryset):
        if 'no_page' in self.request.query_params:
            return None

        return super().paginate_queryset(queryset)

    def get_queryset(self):
        q = self.queryset.filter(merchant=self.request.user.merchant)
        category_id = self.request.query_params.get('category_id')
        if category_id:
            q = q.filter(category_id=int(category_id))
        exclude_ids = self.request.query_params.get('exclude_ids')
        if exclude_ids:
            q = q.exclude(id__in=exclude_ids.split(','))
        q = self.get_serializer_class().setup_eager_loading(q)
        return q.order_by('name')

    def create(self, request, *args, **kwargs):
        # cache_key = ('prod-' + str(request.user.merchant.id) +
        #              '-' + self.request.query_params.get('category_id', '-1') +
        #              '-' + str(self.request.query_params.get('page', '1')))
        # cache.delete(cache_key)
        request.data.update({'merchant': self.request.user.merchant.pk})
        return super(ProductViewSet, self).create(request, *args, **kwargs)

    # def list(self, request, *args, **kwargs):
    #     cache_key = ('prod-' + str(request.user.merchant.id) +
    #                  '-' + self.request.query_params.get('category_id', '-1') +
    #                  '-' + str(self.request.query_params.get('page', '1')))
    #     if cache_key in cache:
    #         return Response(cache.get(cache_key))
    #     resp = super(ProductViewSet, self).list(request, *args, **kwargs)
    #     cache.set(cache_key, resp.data)
    #     return resp


class DefaultCategoryViewSet(BaseModelViewSet):
    queryset = Size.objects.all().order_by('-created_at')
    serializer_class = DefaultCategorySerializer
    http_method_names = ['get']


class CategoryViewSet(BaseModelViewSet):
    queryset = Category.objects.all().order_by('-created_at')
    serializer_class = CategorySerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ('make_type', 'body_type', 'application_type', 'quality',)
    search_fields = ['name', ]

    def get_queryset(self):
        return self.queryset.filter(merchant=self.request.user.merchant).order_by('name')

    @action(detail=False)
    def default(self, request, *args, **kwargs):
        size = []
        for s in Size.objects.all():
            size.append({
                'id': s.id,
                'size': s.size
            })
        make_type = []
        for m in MakeType.objects.all():
            make_type.append({
                'id': m.id,
                'make_type': m.type
            })
        return Response({
            'size': size,
            'make_type': make_type
        })

    # def list(self, request, *args, **kwargs):
    #     cache_key = ('cat -' + str(request.user.merchant.id) +
    #                  '-' + str(self.request.query_params.get('page', '1')))
    #     if cache_key in cache:
    #         return Response(cache.get(cache_key))
    #     resp = super(CategoryViewSet, self).list(request, *args, **kwargs)
    #     cache.set(cache_key, resp.data)
    #     return resp

    def create(self, request, *args, **kwargs):
        size = Size.objects.get(id=request.data['size_id'])
        data = {
            'merchant': request.user.merchant.id,
            'name': size.size,
            'height_in_inches': size.height_in_inches,
            'width_in_inches': size.width_in_inches,
            'height_in_mm': size.height_in_mm,
            'width_in_mm': size.width_in_mm,
            'make_type': None,
            'application_type': size.application_type.pk if size.application_type else None,
            'body_type': size.body_type.pk if size.body_type else None,
            'quality': size.quality.pk if size.quality else None
        }
        if request.data.get('make_type_id'):
            make_type = MakeType.objects.get(id=request.data['make_type_id'])
            data['make_type'] = make_type.pk
            data['name'] = size.size + ' ' + make_type.type

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class ImageViewSet(BaseModelViewSet):
    queryset = Image.objects.all().order_by('-created_at')
    serializer_class = ImageSerializer

    def get_queryset(self):
        product = Product.objects.get(id=self.request.query_params.get('product_id'),
                                      merchant=self.request.user.merchant)
        return self.queryset.filter(product=product)

    def create(self, request, *args, **kwargs):
        product = Product.objects.filter(id=request.data.get('product'), merchant=self.request.user.merchant)
        if not product.exists():
            raise Exception("Merchant does not have access to the product")
        return super(ImageViewSet, self).create(request, *args, **kwargs)


class DefaultValueViewSet(APIView):
    def get(self, request, format=None):
        category_id = request.GET.get('category_id')
        category = Category.objects.get(id=category_id)
        resp = {
            'application_type': ApplicationType.objects.all().values('id', 'type'),
            'make_type': None,
            'surface_type': SurfaceType.objects.all().values('id', 'type'),
            'body_type': BodyType.objects.all().values('id', 'type'),
            'quality': Quality.objects.all().values('id', 'type'),
            'height_in_mm': category.height_in_mm,
            'width_in_mm': category.width_in_mm,
            'height_in_inches': category.height_in_inches,
            'width_in_inches': category.width_in_inches,
            'coverage_per_piece_in_sqm': category.coverage_per_piece_in_sqm,
            'coverage_per_piece_in_sqft': category.coverage_per_piece_in_sqft,
            'packing_per_box': category.default_packing_per_box,
            'brands': list(set([a.upper() for a in
                                set(Product.objects.filter(merchant=request.user.merchant).values_list('brand',
                                                                                                       flat=True))]))
        }
        if category.make_type:
            resp['make_type'] = {'id': category.make_type.id, 'type': category.make_type.type}
        return Response(resp)


class ProductQuantityLogViewset(viewsets.ModelViewSet):
    queryset = ProductQuantityLog.objects.all().order_by('-created_at')
    serializer_class = ProductQuantityLogSerializer
    http_method_names = ['get']
    page_size = 50

    def get_queryset(self):
        return self.queryset.filter(product=self.request.GET['product_id'])
