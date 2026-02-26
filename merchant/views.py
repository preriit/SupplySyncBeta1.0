from user.models import User

from rest_framework import viewsets
from rest_framework import permissions
from rest_framework import status
from rest_framework.response import Response

from .serializers import MerchantSerializer, BrandSerializer, StaffSerializer
from .permission import AdminPermission
from user.views import UserViewSet
from .models import Merchant, Brand, Staff
from django.db import transaction
from user.verify import send_otp, verify_otp


class MerchantViewSet(viewsets.ModelViewSet):
    queryset = Merchant.objects.all().order_by('-created_at')
    serializer_class = MerchantSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        request.data['owner'] = request.user.id
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        obj = serializer.save()
        if not self.request.user.merchant:
            self.request.user.merchant = obj
            self.request.user.save()


class BrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.all().order_by('-created_at')
    serializer_class = BrandSerializer
    permission_classes = [permissions.IsAuthenticated]


class StaffViewSet(viewsets.ModelViewSet):
    queryset = Staff.objects.all()
    serializer_class = StaffSerializer
    permission_classes = [AdminPermission]

    def get_queryset(self):
        return self.queryset.filter(merchant=self.request.user.merchant)

    def retrieve(self, request, *args, **kwargs):
        staff = self.get_object()
        return Response({
            'email': staff.email,
            'phone': staff.phone.replace(' ', '')[-10:] if staff.phone else "",
            'id': staff.id,
            'name': staff.name,
            'permission': staff.permission,
            'is_verified': staff.user and staff.user.is_verified,
            'active': staff.active
        })

    def list(self, request, *args, **kwargs):
        resp = []
        for staff in self.get_queryset().order_by('-active', 'name'):
            resp.append({
                'email': staff.email,
                'phone': staff.phone.replace(' ', '')[-10:] if staff.phone else "",
                'id': staff.id,
                'name': staff.name,
                'permission': staff.permission,
                'is_verified': staff.user and staff.user.is_verified,
                'active': staff.active
            })
        return Response(resp)
        # raise exception(AuthenticationFailed('You do not have permission to remove staff'))

    def partial_update(self, request, *args, **kwargs):
        owner = request.user.merchant.owner
        if not request.data.get('otp'):
            if owner.phone:
                send_otp(owner.phone, 'sms')
            elif owner.email:
                send_otp(owner.email, 'email')
            return Response({})
        else:
            if owner.phone:
                if not verify_otp(owner.phone, request.data['otp'], 'sms'):
                    return Response({"message": "Verification Failed"}, status=status.HTTP_400_BAD_REQUEST)
            elif owner.email:
                if not verify_otp(owner.email, request.data['otp'], 'email'):
                    return Response({"message": "Verification Failed"}, status=status.HTTP_400_BAD_REQUEST)
        staff = self.get_object()
        with transaction.atomic():
            user = staff.user
            if user:
                if 'permission' in request.data:
                    user.permission = request.data['permission']
                if 'active' in request.data:
                    if request.data['active']:
                        user.merchant = self.request.user.merchant
                    else:
                        user.merchant = None
                user.save()
            super(StaffViewSet, self).partial_update(request, *args, **kwargs)
        return self.retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        # with transaction.atomic():
        # resp = UserViewSet.as_view({'post': 'create'})(request._request, *args,
        #                                         **{'no_otp': True, 'permission': request.data['permission'],
        #                                          'merchant': request.user.merchant})
        # if resp.status_code > 201:
        #     return resp
        # staff = User.objects.get(username=request.data[request.data['type']])
        # staff = request.user.merchant.create_staff(name=request.data.get('name', ''), user=staff)
        owner = request.user.merchant.owner
        if not request.data.get('otp'):
            if owner.phone:
                send_otp(owner.phone, 'sms')
            elif owner.email:
                send_otp(owner.email, 'email')
            return Response({})
        else:
            to = owner.phone or owner.email
            if not verify_otp(to, request.data['otp'], 'sms' if owner.phone else 'email'):
                return Response({"message": "Verification Failed"}, status=status.HTTP_400_BAD_REQUEST)
        staff = request.user.merchant.create_staff(name=request.data.get('name', ''), phone=request.data.get('phone'),
                                                   email=request.data.get('email'))
        return Response({
            'email': staff.email,
            'phone': staff.phone.replace(' ', '')[-10:] if staff.phone else "",
            'id': staff.id,
            'name': staff.name,
            'permission': staff.permission,
            'is_verified': staff.user and staff.user.is_verified,
            'active': staff.active
        })
