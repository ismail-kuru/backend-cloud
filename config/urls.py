from django.urls import path

from images import views

urlpatterns = [
    path("health", views.health),
    path("get/resolution", views.get_resolution),
    path("convert/grayscale", views.convert_grayscale),
]
