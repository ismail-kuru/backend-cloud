from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings
from PIL import Image


def image_file(size=(64, 48), color=(255, 0, 0)):
    """A small one-color PNG, as the app would upload it."""
    data = BytesIO()
    Image.new("RGB", size, color).save(data, format="PNG")
    return SimpleUploadedFile("image.png", data.getvalue(), content_type="image/png")


class HealthTests(SimpleTestCase):
    def test_returns_the_version(self):
        with self.settings(VERSION="1.2.3"):
            response = self.client.get("/health")
        self.assertEqual(response.json(), {"status": "ok", "version": "1.2.3"})


class ResolutionTests(SimpleTestCase):
    url = "/get/resolution"

    def test_returns_width_and_height(self):
        response = self.client.post(self.url, {"image": image_file((64, 48))})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"width": 64, "height": 48})

    def test_without_an_image(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_with_a_file_that_is_not_an_image(self):
        text = SimpleUploadedFile("image.png", b"hello")
        response = self.client.post(self.url, {"image": text})
        self.assertEqual(response.status_code, 400)

    @override_settings(MAX_IMAGE_BYTES=10)
    def test_with_a_file_that_is_too_large(self):
        response = self.client.post(self.url, {"image": image_file()})
        self.assertEqual(response.status_code, 400)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)


class GrayscaleTests(SimpleTestCase):
    url = "/convert/grayscale"

    def test_returns_a_gray_png_of_the_same_size(self):
        response = self.client.post(self.url, {"image": image_file((64, 48))})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")
        result = Image.open(BytesIO(response.content))
        self.assertEqual((result.mode, result.size), ("L", (64, 48)))
        self.assertEqual(result.getpixel((0, 0)), 76)  # pure red: 0.299 * 255

    def test_without_an_image(self):
        self.assertEqual(self.client.post(self.url).status_code, 400)
