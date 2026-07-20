from django.urls import path
from . import views

urlpatterns = [
    path("", views.atm_list, name="atm_list"),
]
