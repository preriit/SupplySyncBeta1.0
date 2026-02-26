from rest_framework import serializers

from user.models import User

from django.contrib.auth.hashers import make_password


class UserSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(max_length=20, required=False)
    password = serializers.CharField(required=False)

    def to_internal_value(self, data):
        super(UserSerializer, self).to_internal_value(data)
        data['password'] = make_password(data['password'])
        return data

    class Meta:
        model = User
        fields = '__all__'
