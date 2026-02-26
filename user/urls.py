from django.urls import include, path

from .views import UserViewSet, UserProfileViewSet

urlpatterns = [
    path('verify_otp/', UserViewSet.as_view({'post': 'verify_otp'}), name='verify_otp'),
    path('resend_activation/', UserViewSet.as_view({'post': 'resend_activation'}), name='resend_activation'),
    path('password_reset/', UserViewSet.as_view({'post': 'password_reset'}), name='password_reset'),
    path('forgot_password/', UserViewSet.as_view({'post': 'forgot_password'}), name='forgot_password'),
    path('login/', UserViewSet.as_view({'post': 'login'}), name='login'),
    path('', UserViewSet.as_view({'post': 'create'}), name='register'),
    path('details/', UserProfileViewSet.as_view({'get': 'user_details'}), name='user_details'),
    path('create_staff/', UserProfileViewSet.as_view({'post': 'create_staff'}), name='create_staff'),
    path('staff_permission/', UserProfileViewSet.as_view({'patch': 'staff_permission'}), name='staff_permission'),
    path('staff/', UserProfileViewSet.as_view({'delete': 'remove_staff'}), name='remove_staff'),
    path('staffs/', UserProfileViewSet.as_view({'get': 'get_staffs'}), name='get_staffs'),
]
