from django.contrib import admin
from .models import Region, UserProfile, ATM, Ticket, Repair

@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "manager",
    )

    search_fields = (
        "name",
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "role",
        "region",
    )

    list_filter = (
        "role",
        "region",
    )

    search_fields = (
        "user__username",
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        if request.user.is_superuser:
            return qs

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return qs.none()

        if profile.role == "SUPER_ADMIN":
            return qs

        if profile.role == "REGION_ADMIN":
            return qs.filter(region=profile.region)

        return qs.none()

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
        "assigned_to",
    )

    search_fields = (
        "description",
        "atm__serial_number",
        "assigned_to__username",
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
