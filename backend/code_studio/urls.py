
from django.urls import path
from . import views

app_name = "code_studio"

urlpatterns = [
    path("", views.studio_view, name="studio"),
]
