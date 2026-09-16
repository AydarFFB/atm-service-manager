from django.urls import path
from . import views

urlpatterns = [
    path("", views.atm_list, name="atm_list"),
    path("export/", views.atm_export, name="atm_export"),
    path("import/", views.atm_import, name="atm_import"),
    path("create/", views.atm_create, name="atm_create"),
    path("<int:pk>/edit/", views.atm_update, name="atm_update"),
    path("<int:pk>/archive/", views.atm_archive, name="atm_archive"),
    path("archive/", views.atm_archive_list, name="atm_archive_list"),
    path("<int:pk>/", views.atm_detail, name="atm_detail"),
    path("tickets/", views.ticket_list, name="ticket_list"),
    path("tickets/create/", views.ticket_create, name="ticket_create"),
    path("tickets/<int:pk>/status/", views.ticket_status_update, name="ticket_status_update",),
    path("tickets/<int:pk>/", views.ticket_detail, name="ticket_detail"),
    path(
    "tickets/<int:pk>/assign/",
    views.ticket_assign,
    name="ticket_assign",
),

path(
    "tickets/<int:pk>/take/",
    views.ticket_take,
    name="ticket_take",
),
path(
    "tickets/<int:pk>/close/",
    views.ticket_close,
    name="ticket_close",
),
]
