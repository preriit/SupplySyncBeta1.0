from threading import local
import uuid

from django.utils.functional import SimpleLazyObject

_thread_locals = local()


def get_ongoing_request():
    return getattr(_thread_locals, 'request', None)


def get_task_id():
    return getattr(_thread_locals, 'task_id', None)


def get_request_id():
    return getattr(_thread_locals, 'request_id', None)


class RequestMiddleware(object):

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Code to be executed for each request before
        # the view (and later middleware) are called.

        _thread_locals.task_id = uuid.uuid4().hex
        _thread_locals.request_id = uuid.uuid4().hex

        _thread_locals.request = SimpleLazyObject(lambda: request)

        response = self.get_response(request)

        # Code to be executed for each request/response after
        # the view is called.

        return response
