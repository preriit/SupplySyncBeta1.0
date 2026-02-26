from django.shortcuts import render
from .aws import upload_to_s3
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from rest_framework import viewsets
from django.core.cache import cache
from rest_framework.response import Response


# Create your views here.
@csrf_exempt
def upload_image(request):
    if request.FILES.get("image"):
        url = upload_to_s3(request.FILES['image'].name, request.FILES['image'])
        return JsonResponse({"image_url": url})


class BaseModelViewSet(viewsets.ModelViewSet):
    def dispatch(self, request, *args, **kwargs):
        req = self.initialize_request(request, *args, **kwargs)
        self.check_permissions(req)
        cache_key = ('' if req.user.is_anonymous else str(req.user.merchant.id)) + '-' + request.get_full_path()
        if request.method == 'GET':
            if cache_key in cache:
                self.args = args
                self.kwargs = kwargs
                request = self.initialize_request(request, *args, **kwargs)
                cache_key = str(request.user.merchant.id) + '-' + request.get_full_path()
                self.request = request
                self.headers = self.default_response_headers
                return self.finalize_response(request, Response(cache.get(cache_key)), *args, **kwargs)
            response = super().dispatch(request, *args, **kwargs)
            cache.set(cache_key, response.data)
        else:
            if request.method != 'POST':
                cache_key = '/'.join(cache_key.split('/')[:-2])
            [cache.delete(k) for k in cache.keys(search='*' + cache_key + '*')]
            response = super().dispatch(request, *args, **kwargs)
        return response
