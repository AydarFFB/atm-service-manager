from django import forms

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
