from django import forms
from django.contrib.auth.models import User

from atm.models import (
    UserProfile,
    Region,
    Bank,
    REGION_ADMIN,
    SERVICE_ENGINEER,
    BANK_EMPLOYEE,
)


class UserCreateForm(forms.Form):

    username = forms.CharField(
        label="Логин",
        max_length=150,
    )

    first_name = forms.CharField(
        label="Имя",
        max_length=150,
        required=False,
    )

    last_name = forms.CharField(
        label="Фамилия",
        max_length=150,
        required=False,
    )

    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput,
        min_length=6,
    )

    role = forms.ChoiceField(
        label="Роль",
        choices=[
            (REGION_ADMIN, "Начальник региона"),
            (SERVICE_ENGINEER, "Сервисный инженер"),
            (BANK_EMPLOYEE, "Сотрудник банка"),
        ],
    )

    region = forms.ModelChoiceField(
        label="Регион",
        queryset=Region.objects.all(),
    )

    bank = forms.ModelChoiceField(
        label="Банк",
        queryset=Bank.objects.all(),
        required=False,
    )

    def clean_username(self):
        username = self.cleaned_data["username"]

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "Пользователь с таким логином уже существует."
            )

        return username

    def clean(self):
        cleaned_data = super().clean()

        role = cleaned_data.get("role")
        bank = cleaned_data.get("bank")

        if role == BANK_EMPLOYEE and not bank:
            self.add_error(
                "bank",
                "Для сотрудника банка необходимо выбрать банк.",
            )

        if role != BANK_EMPLOYEE:
            cleaned_data["bank"] = None

        return cleaned_data

class UserEditForm(forms.Form):

    username = forms.CharField(
        label="Логин",
        max_length=150,
    )

    first_name = forms.CharField(
        label="Имя",
        max_length=150,
        required=False,
    )

    last_name = forms.CharField(
        label="Фамилия",
        max_length=150,
        required=False,
    )

    role = forms.ChoiceField(
        label="Роль",
        choices=[
            (REGION_ADMIN, "Начальник региона"),
            (SERVICE_ENGINEER, "Сервисный инженер"),
            (BANK_EMPLOYEE, "Сотрудник банка"),
        ],
    )

    region = forms.ModelChoiceField(
        label="Регион",
        queryset=Region.objects.all(),
    )

    bank = forms.ModelChoiceField(
        label="Банк",
        queryset=Bank.objects.all(),
        required=False,
    )

    is_active = forms.BooleanField(
        label="Активный пользователь",
        required=False,
    )
