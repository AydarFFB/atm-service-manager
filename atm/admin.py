from django.contrib import admin
from .models import ATM, Ticket, Repair, Region

@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    search_fields = ("name",)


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
        "assigned_to",
        "created_at",
    )

    list_filter = (
        "status",
    )

    search_fields = (
        "id",
        "description",
        "assigned_to",
        "atm__serial_number",
    )


@admin.register(Repair)
class RepairAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "atm",
        "repair_date",
    )

    search_fields = (
        "atm__serial_number",
    )
