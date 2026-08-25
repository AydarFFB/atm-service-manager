from django.utils import timezone
from django.contrib import admin
from .models import (
    Bank,
    Region,
    UserProfile,
    ATM,
    Ticket,
    Repair,
    SUPER_ADMIN,
    REGION_ADMIN,
    SERVICE_ENGINEER,
    BANK_EMPLOYEE,
)

@admin.register(Bank)
class BankAdmin(admin.ModelAdmin):
    list_display = (
        "name",
    )

    search_fields = (
        "name",
    )

    def has_view_permission(self, request, obj=None):
        if request.user.is_superuser:
            return True

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return False

        return profile.is_super_admin

    def has_add_permission(self, request):
        if request.user.is_superuser:
            return True

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return False

        return profile.is_super_admin

    def has_change_permission(self, request, obj=None):
        if request.user.is_superuser:
            return True

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return False

        return profile.is_super_admin

    def has_delete_permission(self, request, obj=None):
        if request.user.is_superuser:
            return True

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return False

        return profile.is_super_admin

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

    def has_view_permission(self, request, obj=None):
        if request.user.is_superuser:
            return True

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return False

        if profile.is_super_admin:
            return True

        if profile.is_region_admin:
            if obj is None:
                return True
            return obj.region == profile.region

        return False

    def has_change_permission(self, request, obj=None):
        if request.user.is_superuser:
            return True

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return False

        if profile.is_super_admin:
            return True

        if profile.is_region_admin:
            if obj is None:
                return True
            return obj.region == profile.region

        return False

    def get_readonly_fields(self, request, obj=None):
        if request.user.is_superuser:
            return ()

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return ()

        if profile.is_region_admin:
            return ("region",)

        return ()

    def has_delete_permission(self, request, obj=None):
        if request.user.is_superuser:
            return True

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return False

        return profile.is_super_admin

    def has_add_permission(self, request):
        if request.user.is_superuser:
            return True

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return False

        return profile.is_super_admin or profile.is_region_admin

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)

        if request.user.is_superuser:
            return form

        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            return form

        if profile.is_region_admin:

            form.base_fields["region"].queryset = Region.objects.filter(
                id=profile.region.id
            )

            form.base_fields["role"].choices = [
                (SERVICE_ENGINEER, "Сервисный инженер"),
                (BANK_EMPLOYEE, "Сотрудник банка"),
            ]

        return form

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
        "assigned_to",
        "status",
        "created_at",
        "updated_at",
        "closed_at",
    )

    list_filter = (
        "status",
        "assigned_to",
        "created_at",
    )

    search_fields = (
        "description",
        "atm__serial_number",
        "assigned_to__username",
    )

    ordering = (
        "-created_at",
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
