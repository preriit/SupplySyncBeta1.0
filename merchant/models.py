from django.db import models

from cities_light.models import City, Region, Country
from phonenumber_field.modelfields import PhoneNumberField
from user.models import User
from user import choices

from base.models import BaseModel


# Create your models here.
class Merchant(BaseModel):
    name = models.CharField('Name of the Organization', max_length=128)
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    website = models.URLField(blank=True, null=True)
    gst_number = models.CharField(max_length=20, null=True, blank=True)
    pan = models.CharField(max_length=20, null=True, blank=True)
    owner = models.ForeignKey(User, related_name='merchant1', on_delete=models.CASCADE)

    # Address Fields
    address1 = models.CharField(max_length=255, null=True, blank=True)
    address2 = models.CharField(max_length=255, null=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.DO_NOTHING)
    region = models.ForeignKey(Region, on_delete=models.DO_NOTHING)
    city = models.ForeignKey(City, on_delete=models.DO_NOTHING)
    postal_code = models.CharField(max_length=20)

    def __str__(self):
        return self.name

    def create_staff(self, name, user=None, phone=None, email=None):
        # Handle owner as staff
        staff = Staff.objects.filter(active=True)
        if user:
            staff = staff.filter(user=user)
        if phone:
            staff = staff.filter(phone=phone)
        if email:
            staff = staff.filter(email=email)
        if staff.count() > 0 or (self.owner and self.owner == user) and (
                self.owner.email and self.owner.email == email) or (self.owner.phone and self.owner.phone == phone):
            raise Exception("Staff already part of another organization")
        return Staff.objects.create(name=name, phone=phone, email=email, user=user, merchant=self)

    def remove_staff(self, user):
        self.staff.filter(user=user).update(active=False)


class Staff(BaseModel):
    name = models.CharField(max_length=200)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    merchant = models.ForeignKey(Merchant, related_name='staff', on_delete=models.CASCADE)
    active = models.BooleanField(default=True)
    permission = models.CharField(choices=choices.PERMISSIONS, max_length=20, default=choices.VIEWER)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.active:
            self.user.merchant = None
            self.user.save()
        super().save(*args, **kwargs)


class Brand(BaseModel):
    name = models.CharField(max_length=50)
    logo = models.ImageField(null=True, blank=True)

    def __str__(self):
        return self.name
