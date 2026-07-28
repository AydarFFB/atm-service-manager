from django import forms

from atm.models import ATM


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
