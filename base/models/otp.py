from django.db import models
import math, random
import pytz
from datetime import datetime, timedelta

CHANNEL = (
    ('sms', 'sms'),
    ('email', 'email')
)


class OTP(models.Model):
    channel = models.CharField(max_length=20, choices=CHANNEL)
    receiver = models.CharField(max_length=128, db_index=True)
    otp = models.CharField(max_length=20)
    length = models.PositiveIntegerField()
    expire_at = models.DateTimeField(db_index=True)

    def __str__(self):
        return self.channel + ' ' + self.receiver

    def __call__(self, *args, **kwargs):
        otp = OTP.objects.filter(receiver=self.receiver, expire_at__gte=datetime.now())
        if otp.count() > 0:
            return otp.first()
        return super(OTP, self).__call__(*args)

    def _generate_otp(self):
        digits = "0123456789"
        otp = ''
        for i in range(int(self.length)):
            otp += digits[math.floor(random.random() * 10)]
        return otp

    def verify_otp(self, otp):
        if datetime.now(tz=pytz.UTC) > self.expire_at:
            return "OTP Expired"
        if self.otp != otp:
            return "Incorrect OTP"
        return True

    def save(self, *args, **kwargs):
        if not self.otp:
            self.otp = self._generate_otp()
        if not self.expire_at:
            self.expire_at = datetime.now(tz=pytz.UTC) + timedelta(minutes=10)
        super(OTP, self).save(*args, **kwargs)
