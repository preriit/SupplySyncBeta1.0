from rest_framework.response import Response
from rest_framework import status
import logging
import traceback

logger = logging.getLogger()


# custom_exception_handler.py
def exception_handler(exc, context):
    # Call REST framework's default exception handler first,
    # to get the standard error response.
    ex = Exception(exc, context)
    logger.exception(ex)
    response = {}
    status_code = 400
    # Now add the HTTP status code to the response.
    if ex is not None:
        status_code = getattr(exc, 'status_code', status_code)
        errors = getattr(exc, 'data', {})
        message = getattr(exc, 'detail', str(exc))
        key = ''
        if isinstance(message, dict):
            key = next(iter(message))
            message = message[key]
        if isinstance(message, list):
            message = "" if len(message) == 0 else message[0]
        message = key + ": " + str(message) if key else message
        response = {'data': errors, 'message': message, 'success': 'failure'}

    return Response(response, status=status_code)


def exception(ex, data=None):
    if not data:
        data = {}
    ex.data = data
    return ex
