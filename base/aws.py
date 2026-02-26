import os
import uuid
import boto3
from django.conf import settings


def upload_to_s3(name, image_data):
    filename = str(uuid.uuid4()) + os.path.splitext(name)[1]
    s3 = boto3.client('s3', aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                      aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY)
    s3.put_object(ACL='public-read', Body=image_data, Key=filename,
                  ContentType="image/" + os.path.splitext(name)[1][1:],
                  Bucket=settings.AWS_STORAGE_BUCKET_NAME)
    return 'https://images.supplysync.in/%s' % filename
