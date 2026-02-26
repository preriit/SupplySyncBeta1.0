from django.contrib.auth.models import User

from rest_framework import serializers
from drf_writable_nested.serializers import WritableNestedModelSerializer


class BaseModelSerializer(serializers.ModelSerializer):
    updated_at = serializers.DateTimeField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    # updated_by = serializers.StringRelatedField(read_only=True)
    # created_by = serializers.StringRelatedField(read_only=True)
    # deleted_at = serializers.DateTimeField(read_only=True)
    metadata = serializers.JSONField(read_only=True)

    class Meta:
        fields = '__all__'

    def get_default_field_names(self, declared_fields, info):
        exclude = ['updated_by', 'created_by', 'deleted_at']
        fields = super().get_default_field_names(declared_fields, info)
        for field in exclude:
            if field in fields:
                fields.remove(field)
        return fields


class BaseWritableNestedModelSerializer(WritableNestedModelSerializer):
    updated_at = serializers.DateTimeField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    # updated_by = serializers.StringRelatedField(read_only=True)
    # created_by = serializers.StringRelatedField(read_only=True)
    # deleted_at = serializers.DateTimeField(read_only=True)
    metadata = serializers.JSONField(read_only=True)

    # def delete_reverse_relations_if_need(self, instance, reverse_relations):
    #     for relation in reverse_relations:
    #         items = getattr(instance, relation).get_queryset()
    #         for item in items:
    #             item.delete()
    #     return False

    class Meta:
        fields = '__all__'

    def get_default_field_names(self, declared_fields, info):
        exclude = ['updated_by', 'created_by', 'deleted_at']
        fields = super().get_default_field_names(declared_fields, info)
        for field in exclude:
            if field in fields:
                fields.remove(field)
        return fields
