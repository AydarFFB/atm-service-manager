from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from atm.models import (
    UserProfile,
    Region,
    Bank,
    ROLE_CHOICES,
    SERVICE_ENGINEER,
    BANK_EMPLOYEE,
)

from .forms import UserCreateForm, UserEditForm

@login_required
def user_list(request):
    profile = getattr(request.user, "userprofile", None)

    # Кто вообще имеет доступ
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        users = User.objects.select_related(
            "userprofile",
            "userprofile__region",
            "userprofile__bank",
        )

        regions = Region.objects.all().order_by("name")
        banks = Bank.objects.all().order_by("name")
        roles = ROLE_CHOICES

    elif profile and profile.is_region_admin:
        users = User.objects.select_related(
            "userprofile",
            "userprofile__region",
            "userprofile__bank",
        ).filter(
            userprofile__region=profile.region
        )

        regions = Region.objects.filter(
            id=profile.region_id
        )

        banks = Bank.objects.all().order_by("name")
        roles = ROLE_CHOICES

    else:
        users = User.objects.none()
        regions = Region.objects.none()
        banks = Bank.objects.none()
        roles = []

    # Фильтры
    role = request.GET.get("role", "").strip()
    region = request.GET.get("region", "").strip()
    bank = request.GET.get("bank", "").strip()

    if role:
        users = users.filter(
            userprofile__role=role
        )

    if region.isdigit():
        users = users.filter(
            userprofile__region_id=int(region)
        )

    if bank.isdigit():
        users = users.filter(
            userprofile__bank_id=int(bank)
        )

    users = users.order_by(
        "userprofile__role",
        "username",
    )

    return render(
        request,
        "users/user_list.html",
        {
            "users": users,
            "regions": regions,
            "banks": banks,
            "roles": roles,
            "selected_role": role,
            "selected_region": region,
            "selected_bank": bank,
        },
    )

@login_required
def user_create(request):

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    # Только главный админ и начальник региона
    if not (
        request.user.is_superuser
        or (
            profile
            and (
                profile.is_super_admin
                or profile.is_region_admin
            )
        )
    ):
        return redirect("user_list")

    if request.method == "POST":

        form = UserCreateForm(request.POST)

        # Начальник региона может создавать
        # только пользователей своего региона
        if (
            profile
            and profile.is_region_admin
            and not profile.is_super_admin
        ):
            form.fields["region"].queryset = Region.objects.filter(
                id=profile.region_id
            )

            form.fields["role"].choices = [
                ("SERVICE_ENGINEER", "Сервисный инженер"),
                ("BANK_EMPLOYEE", "Сотрудник банка"),
            ]

        if form.is_valid():

            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
                first_name=form.cleaned_data["first_name"],
                last_name=form.cleaned_data["last_name"],
            )

            UserProfile.objects.create(
                user=user,
                role=form.cleaned_data["role"],
                region=form.cleaned_data["region"],
                bank=form.cleaned_data["bank"],
            )

            return redirect("user_list")

    else:

        form = UserCreateForm()

        # Для начальника региона
        if (
            profile
            and profile.is_region_admin
            and not profile.is_super_admin
        ):
            form.fields["region"].queryset = Region.objects.filter(
                id=profile.region_id
            )

            form.fields["role"].choices = [
                ("SERVICE_ENGINEER", "Сервисный инженер"),
                ("BANK_EMPLOYEE", "Сотрудник банка"),
            ]

    return render(
        request,
        "users/user_form.html",
        {
            "form": form,
            "title": "Добавить пользователя",
        },
    )

@login_required
def user_detail(request, pk):

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    # Только главный админ и начальник региона
    if not (
        request.user.is_superuser
        or (
            profile
            and (
                profile.is_super_admin
                or profile.is_region_admin
            )
        )
    ):
        return redirect("user_list")

    user = User.objects.select_related(
        "userprofile",
        "userprofile__region",
        "userprofile__bank",
    ).filter(
        pk=pk
    ).first()

    if not user:
        return redirect("user_list")

    # Начальник региона не может открыть
    # пользователя другого региона
    if (
        profile
        and profile.is_region_admin
        and not profile.is_super_admin
        and user.userprofile.region_id != profile.region_id
    ):
        return redirect("user_list")

    return render(
        request,
        "users/user_detail.html",
        {
            "user_obj": user,
        },
    )

@login_required
def user_edit(request, pk):

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    # Только главный админ и начальник региона
    if not (
        request.user.is_superuser
        or (
            profile
            and (
                profile.is_super_admin
                or profile.is_region_admin
            )
        )
    ):
        return redirect("user_list")

    user = User.objects.select_related(
        "userprofile",
        "userprofile__region",
        "userprofile__bank",
    ).filter(
        pk=pk
    ).first()

    if not user:
        return redirect("user_list")

    # Начальник региона работает только со своим регионом
    if (
        profile
        and profile.is_region_admin
        and not profile.is_super_admin
        and user.userprofile.region_id != profile.region_id
    ):
        return redirect("user_list")

    # Начальник региона не может менять роль на REGION_ADMIN
    allowed_roles = [
        (SERVICE_ENGINEER, "Сервисный инженер"),
        (BANK_EMPLOYEE, "Сотрудник банка"),
    ]

    if request.method == "POST":

        form = UserEditForm(request.POST)

        if profile and profile.is_region_admin:
            form.fields["region"].queryset = Region.objects.filter(
                id=profile.region_id
            )
            form.fields["role"].choices = allowed_roles

        if form.is_valid():

            user.username = form.cleaned_data["username"]
            user.first_name = form.cleaned_data["first_name"]
            user.last_name = form.cleaned_data["last_name"]
            user.is_active = form.cleaned_data["is_active"]
            user.save()

            user_profile = user.userprofile
            user_profile.role = form.cleaned_data["role"]
            user_profile.region = form.cleaned_data["region"]
            user_profile.bank = form.cleaned_data["bank"]
            user_profile.save()

            return redirect(
                "user_detail",
                pk=user.pk,
            )

    else:

        form = UserEditForm(
            initial={
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.userprofile.role,
                "region": user.userprofile.region,
                "bank": user.userprofile.bank,
                "is_active": user.is_active,
            }
        )

        if profile and profile.is_region_admin:
            form.fields["region"].queryset = Region.objects.filter(
                id=profile.region_id
            )
            form.fields["role"].choices = allowed_roles

    return render(
        request,
        "users/user_edit.html",
        {
            "form": form,
            "user_obj": user,
        },
    )
