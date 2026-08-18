from django import forms
from django.contrib.auth.models import User
from atm.models import ATM, Ticket


class ATMForm(forms.ModelForm):

    class Meta:
        model = ATM

        fields = [
            "bank",
            "region",
            "city",
            "address",
            "model",
            "serial_number",
            "inventory_number",
            "install_date",
            "status",
            "comment",
        ]

        widgets = {
            "install_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "address": forms.Textarea(attrs={"rows": 3}),
            "comment": forms.Textarea(attrs={"rows": 3}),
        }

class TicketForm(forms.ModelForm):

    class Meta:
        model = Ticket

        fields = [
            "atm",
            "description",
            "bank_comment",
            "assigned_to",
        ]

        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 4}
            ),
            "bank_comment": forms.Textarea(
                attrs={"rows": 3}
            ),
        }

class TicketAssignForm(forms.Form):

    engineer = forms.ModelChoiceField(
        queryset=User.objects.none(),
        empty_label="Выберите инженера",
    )

    def __init__(self, *args, region=None, **kwargs):
        super().__init__(*args, **kwargs)

        engineers = User.objects.filter(
            userprofile__role="SERVICE_ENGINEER"
        )

        if region is not None:
            engineers = engineers.filter(
                userprofile__region=region
            )

        self.fields["engineer"].queryset = engineers.order_by(
            "username"
        )
