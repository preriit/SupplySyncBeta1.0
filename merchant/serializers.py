from .models import Merchant, Brand, Staff
from base.serializers import BaseModelSerializer


class MerchantSerializer(BaseModelSerializer):
    class Meta:
        model = Merchant
        fields = '__all__'

    def update(self, instance, validated_data):
        validated_data.pop('owner', None)
        validated_data.pop('owner_id', None)
        return super().update(instance, validated_data)

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['city'] = {'name': instance.city.name_ascii, 'id': instance.city.id}
        rep['region'] = {'name': instance.region.name, 'id': instance.region.id}
        rep['country'] = {'name': instance.country.name, 'id': instance.country.id}
        rep['owner'] = instance.owner.username
        return rep


class BrandSerializer(BaseModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'


class StaffSerializer(BaseModelSerializer):
    class Meta:
        model = Staff
        fields = '__all__'
