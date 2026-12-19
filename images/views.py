"""The endpoints of the cloud backend. The app sends the image in the form field "image"."""

import logging
from io import BytesIO

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from PIL import Image

logger = logging.getLogger(__name__)

FORMATS = ["PNG", "JPEG", "WEBP"]


class ImageError(Exception):
    """The request has no usable image. The message is sent back to the app."""


def read_image(request):
    """Return the uploaded image, or raise ImageError."""
    upload = request.FILES.get("image")
    if upload is None:
        raise ImageError('Send an image in the form field "image".')
    if upload.size > settings.MAX_IMAGE_BYTES:
        raise ImageError("The image is larger than 10 MB.")
    try:
        image = Image.open(upload, formats=FORMATS)
        image.load()  # open() reads only the header; load() also finds damaged files
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise ImageError("The file is not a PNG, JPEG or WebP image.") from error
    logger.info(
        "%s: received %s, %dx%d, %d bytes",
        request.path,
        image.format,
        image.width,
        image.height,
        upload.size,
    )
    return image


def bad_request(request, error):
    logger.warning("%s: rejected: %s", request.path, error)
    return JsonResponse({"error": str(error)}, status=400)


@require_GET
def health(request):
    """GET /health -> the running version. The CD workflow checks it after a deployment."""
    return JsonResponse({"status": "ok", "version": settings.VERSION})


# A mobile app has no cookies, so there is no session that a CSRF attack could misuse.
@csrf_exempt
@require_POST
def get_resolution(request):
    """POST /get/resolution -> {"width": 512, "height": 512}"""
    try:
        image = read_image(request)
    except ImageError as error:
        return bad_request(request, error)
    return JsonResponse({"width": image.width, "height": image.height})


@csrf_exempt
@require_POST
def convert_grayscale(request):
    """POST /convert/grayscale -> the same image in shades of gray, as a PNG file"""
    try:
        image = read_image(request)
    except ImageError as error:
        return bad_request(request, error)
    output = BytesIO()
    # Mode "L" keeps one brightness value per pixel: 0.299 R + 0.587 G + 0.114 B.
    image.convert("L").save(output, format="PNG")
    logger.info("%s: returned a grayscale PNG, %d bytes", request.path, output.tell())
    return HttpResponse(output.getvalue(), content_type="image/png")
