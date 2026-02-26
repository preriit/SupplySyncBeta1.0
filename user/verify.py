import requests
import json
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from base.helpers import generate_otp, verify_otp as base_verify_otp

client = Client('ACabfbc4f88d9613e8d4a8e4b07d673dda', 'f12ffd44d391a03ce095d5e3521899ee')
verify = client.verify.v2.services('MG17b49f2abedbaf5e0c9020460bfe59f9')  # 'VA8fbf530938210541483c42d60803b83c')

api_key = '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'


def send_otp(to, channel):
    if channel == 'sms':
        requests.get('https://2factor.in/API/V1/67aaa141-5203-11ee-addf-0200cd936042/SMS/%s/AUTOGEN/OTP1' % to)
    elif channel == 'email':
        otp = generate_otp(channel, to)
        url = 'https://api.brevo.com/v3/smtp/email'
        html_content = '<html><head></head><body><p>Hello,</p><p>Your OTP for supply sync is %s.</p></body></html>' % otp
        header = {'accept': 'application/json', 'content-type': 'application/json', 'api-key': api_key}
        body = {
            'sender': {
                'name': 'Supply Sync',
                'email': 'srm.slg@gmail.com'
            },
            'to': [{
                'email': to
            }],
            'subject': 'Supply Sync OTP',
            'htmlContent': html_content
        }
        requests.post(url, headers=header, data=json.dumps(body))


def verify_otp(to, code, channel):
    if channel == 'sms':
        try:
            resp = requests.get(
                'https://2factor.in/API/V1/67aaa141-5203-11ee-addf-0200cd936042/SMS/VERIFY3/%s/%s' % (to, code))
            if resp.json().get('Status') == 'Success':
                return True
        except:
            pass
        return False
    return base_verify_otp(to, code, channel)
