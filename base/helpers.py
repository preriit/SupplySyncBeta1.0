from datetime import datetime
from base.models import OTP


def generate_otp(channel, to):
    otp = OTP.objects.filter(receiver=to, channel=channel, expire_at__gte=datetime.now())
    if otp.count() > 0:
        return otp.first().otp
    otp = OTP.objects.create(channel=channel, receiver=to, length=6)
    return otp.otp


def verify_otp(to, otp, channel):
    otp_obj = OTP.objects.filter(receiver=to, channel=channel).order_by('-expire_at').first()
    if otp_obj:
        verified = otp_obj.verify_otp(otp)
        if verified != True:
            raise Exception(verified)
    else:
        return "Otp not generated"
    return True
