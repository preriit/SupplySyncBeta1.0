from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import AuthenticationFailed, ValidationError

from user.serializers import UserSerializer
from user.models import User
from user.verify import send_otp, verify_otp
from base.exception import exception
from user import choices
import logging
from django.db import transaction
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.contrib.auth.hashers import check_password
from datetime import timedelta

logger = logging.getLogger()


# Create your views here.

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = []
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        request.data['is_verified'] = False
        request.data['first_name'], request.data['last_name'] = (request.data.pop('name', '') + ' ').split(' ')[:2]
        typ = request.data.pop('type', '')
        if typ == 'phone':
            request.data['username'] = request.data['phone']
            user = User.objects.filter(username=request.data['username'])
            if user.count() == 0:
                super().create(request, *args, **kwargs)
            elif user.first().is_verified:
                raise Exception("User Already Exists")
            send_otp(request.data['phone'], 'sms')
            return Response({"message": "Otp Sent to phone."}, status=status.HTTP_201_CREATED)
        elif typ == 'email':
            request.data['username'] = request.data['email'].lower()
            user = User.objects.filter(username=request.data['username'])
            if user.count() == 0:
                super().create(request, *args, **kwargs)
            elif user.first().is_verified:
                raise Exception("User Already Exists")
            send_otp(request.data['email'].lower(), 'email')
            return Response({"message": "Otp Sent to Email."}, status=status.HTTP_201_CREATED)
        else:
            raise exception(ValidationError("Invalid type"))

    def resend_activation(self, request, *args, **kwargs):
        if request.data['type'] == 'phone':
            send_otp(request.data['phone'], 'sms')
            return Response({"message": "Otp Sent Successfully."}, status=status.HTTP_201_CREATED)
        elif request.data['type'] == 'email':
            send_otp(request.data['email'].lower(), 'email')
            return Response({"message": "Activation email resent successfully."}, status=status.HTTP_201_CREATED)
        else:
            raise exception(ValidationError("Invalid type"))

    def verify_otp(self, request, *args, **kwargs):
        if request.data['type'] == 'phone':
            to = request.data['phone']
            user = User.objects.get(phone=request.data['phone'])
            channel = 'sms'
        elif request.data['type'] == 'email':
            to = request.data['email']
            user = User.objects.get(email=request.data['email'].lower())
            channel = 'email'
        else:
            raise exception(ValidationError("Invalid type"))
        if not verify_otp(to, request.data['otp'], channel):
            return Response({"message": "Verification Failed"}, status=status.HTTP_400_BAD_REQUEST)
        user.is_verified = True
        user.save()
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        resp = {'refresh': str(refresh), 'access': str(access_token), 'merchant_id': None}
        try:
            if user.merchant:
                resp['merchant_id'] = user.merchant.id
        except:
            pass
        resp['email'] = user.email
        resp['phone'] = user.phone
        resp['permission'] = user.permission
        return Response(resp, status=status.HTTP_200_OK)

    def password_reset(self, request):
        if request.user and request.user.is_authenticated:
            user = User.objects.get(email=request.data['email'].lower())
            if request.user != user:
                raise exception(AuthenticationFailed('Update request for a different user'))
            if not user.check_password(request.data['old_password']):
                raise exception(AuthenticationFailed('Incorrect Password'))
            if request.data['new_password1'] != request.data['new_password2']:
                raise exception(ValidationError('Passwords do not match'))
            user.set_password(request.data['new_password1'])
            user.save()
            return Response({"message": "Password updated successfully"}, status=status.HTTP_200_OK)
        raise exception(AuthenticationFailed('Please login to reset password'))

    def login(self, request, *args, **kwargs):
        logger.info("new user login")
        if request.data['type'] == 'phone':
            to = request.data['phone']
            channel = 'sms'
            user = User.objects.get(phone=request.data['phone'])
        elif request.data['type'] == 'email':
            to = request.data['email']
            channel = 'email'
            user = User.objects.get(email=request.data['email'])
        else:
            raise exception(ValidationError("Invalid type"))
        if request.data.get('otp'):
            if not verify_otp(to, request.data['otp'], channel):
                return Response({"message": "Verification Failed"}, status=status.HTTP_400_BAD_REQUEST)
            user.is_verified = True
            user.save()
        else:
            if not user.check_password(request.data['password']):
                raise exception(AuthenticationFailed("Incorrect Password."))
        if not user.is_verified:
            raise exception(AuthenticationFailed("User not verified yet. Please login via OTP to verify the user."),
                            {'is_verified': False})
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        resp = {'refresh': str(refresh), 'access': str(access_token), 'merchant_id': None}
        try:
            if user.merchant:
                resp['merchant_id'] = user.merchant.id
        except:
            pass
        resp['email'] = user.email
        resp['phone'] = user.phone
        resp['permission'] = user.permission
        return Response(resp, status=status.HTTP_200_OK)

    def forgot_password(self, request):
        if request.data['type'] == 'phone':
            to = request.data['phone']
            user = User.objects.get(phone=request.data['phone'])
            channel = 'sms'
        elif request.data['type'] == 'email':
            to = request.data['email']
            user = User.objects.get(email=request.data['email'].lower())
            channel = 'email'
        else:
            raise exception(ValidationError("Invalid type"))
        if not verify_otp(to, request.data['otp'], channel):
            return Response({"message": "Verification Failed"}, status=status.HTTP_400_BAD_REQUEST)
        if request.data['new_password1'] != request.data['new_password2']:
            raise exception(ValidationError('Passwords do not match'))
        user.set_password(request.data['new_password1'])
        user.save()
        return Response({"message": "Password updated successfully"}, status=status.HTTP_200_OK)


class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    authentication_classes = [JWTAuthentication]

    def user_details(self, request):
        resp = {}
        if request.user and request.user.is_anonymous:
            return Response({"message": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
        if request.method == 'GET':
            if request.user.merchant:
                resp['name'] = request.user.get_full_name()
                resp['email'] = request.user.email
                resp['phone'] = request.user.phone
                resp['permission'] = request.user.permission
                resp['merchant'] = {}
                if request.user.merchant:
                    resp['merchant'] = {
                        'id': request.user.merchant.id,
                        'name': request.user.merchant.name
                    }
        return Response(resp, status=status.HTTP_200_OK)

    def create_staff(self, request, *args, **kwargs):
        if request.user and request.user.is_authenticated and request.user.permission == choices.ADMIN:
            request.data['is_verified'] = False
            if request.data['permission'] not in [choices.ADMIN, choices.MANAGER, choices.VIEWER]:
                raise exception(ValidationError('Invalid Permission'))
            request.data['permission'] = request.data['permission']
            request.data['merchant'] = request.user.merchant.pk
            if request.data['type'] == 'phone':
                user = User.objects.filter(phone=request.data['phone'])
                if user.count() > 0:
                    if user.merchant:
                        raise exception(ValidationError("Phone number already in records"))
                    else:
                        user.permission = request.data['permission']
                        user.merchant = request.data['merchant']
                        with transaction.atomic():
                            user.save()
                            user.merchant.create_staff(name=request.data.get('name', ''), user=user)
                else:
                    request.data['username'] = request.data['phone']
                    with transaction.atomic():
                        # user = super().create(request, *args, **kwargs)
                        serializer = self.get_serializer(data=request.data)
                        serializer.is_valid(raise_exception=True)
                        user = serializer.save()
                        user.merchant.create_staff(name=request.data.get('name', ''), user=user)
                return Response({"message": "User Added"}, status=status.HTTP_201_CREATED)

            elif request.data['type'] == 'email':
                user = User.objects.filter(email=request.data['email'].lower())
                if user.count() > 0:
                    if user.merchant:
                        raise exception(ValidationError("Email already in records"))
                    else:
                        user.permission = request.data['permission']
                        user.merchant = request.data['merchant']
                        with transaction.atomic():
                            user.save()
                            user.merchant.create_staff(name=request.data.get('name', ''), user=user)
                else:
                    request.data['username'] = request.data['email'].lower()
                    with transaction.atomic():
                        serializer = self.get_serializer(data=request.data)
                        serializer.is_valid(raise_exception=True)
                        user = serializer.save()
                        user.merchant.create_staff(name=request.data.get('name', ''), user=user)
                return Response({"message": "User Added"}, status=status.HTTP_201_CREATED)
            else:
                raise exception(ValidationError("Invalid type"))
        raise exception(AuthenticationFailed('You do not have permission to create staff'))

    def staff_permission(self, request, *args, **kwargs):
        if request.user and request.user.is_authenticated and request.user.permission == choices.ADMIN:
            if request.data['permission'] not in [choices.ADMIN, choices.MANAGER, choices.VIEWER]:
                raise exception(ValidationError('Invalid Permission'))
            staff = User.objects.get(id=request.data['staff_id'], merchant=request.user.merchant)
            staff.permission = request.data['permission']
            staff.save()
            return Response({"message": "User Edited"})
        raise exception(AuthenticationFailed('You do not have permission to edit staff'))

    def remove_staff(self, request, *args, **kwargs):
        if request.user and request.user.is_authenticated and request.user.permission == choices.ADMIN:
            staff = User.objects.get(id=request.data['staff_id'], merchant=request.user.merchant)
            with transaction.atomic():
                staff.merchant.remove_staff(staff)
                staff.merchant = None
                staff.save()
            return Response({"message": "User Removed"})
        raise exception(AuthenticationFailed('You do not have permission to remove staff'))

    def get_staffs(self, request, *args, **kwargs):
        if request.user and request.user.is_authenticated and request.user.permission == choices.ADMIN:
            resp = []
            staffs = request.user.merchant.staff.all()
            for staff in staffs:
                resp.append({
                    'email': staff.user.email,
                    'phone': staff.user.phone,
                    'id': staff.user.id,
                    'name': staff.name,
                    'permission': staff.user.permission,
                    'is_verified': staff.user.is_verified,
                    'active': staff.active
                })
            return Response(resp)
        raise exception(AuthenticationFailed('You do not have permission to remove staff'))
