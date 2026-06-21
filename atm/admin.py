from django.contrib import admin
from .models import ATM, Ticket


@admin.register(ATM)
class ATMAdmin(admin.ModelAdmin):
    list_display = (
        "bank",
        "region",
        "city",
        "serial_number",
        "status",
    )

    search_fields = (
        "serial_number",
        "address",
        "city",
        "bank",
    )

    list_filter = (
        "region",
        "status",
        "city",
    )

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "atm",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
    )

    search_fields = (
        "id",
        "description",
    )
