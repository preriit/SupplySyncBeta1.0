import logging
import json

logger = logging.getLogger()


class RequestResponseLogMiddleware(object):

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Code to be executed for each request before
        # the view (and later middleware) are called.
        try:
            req_body = json.loads(request.body.decode('utf-8'))
        except:
            try:
                req_body = request.body.decode('utf-8')
            except:
                req_body = 'Some binary content'

        logger.info({
            'type': 'request',
            'url': request.build_absolute_uri(),
            'request_body': req_body
        })

        response = self.get_response(request)

        # Code to be executed for each request/response after
        # the view is called.

        try:
            resp = json.loads(response.content.decode('utf-8'))
        except:
            try:
                resp = response.content.decode('utf-8')
            except:
                resp = 'Some binary content'

        logger.info({
            'type': 'response',
            'url': request.build_absolute_uri(),
            'response_body': resp,
            'status_code': response.status_code
        })

        return response
