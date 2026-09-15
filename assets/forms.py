from django import forms
from django.contrib.auth.models import User
from atm.models import ATM, Ticket, Bank, Region


class ATMForm(forms.ModelForm):

    class Meta:
        model = ATM

        fields = [
            "bank",
            "region",
            "city",
            "district",
            "address",
            "model",
            "serial_number",
            "tid",
            "inventory_number",
            "latitude",
            "longitude",
            "ip_address",
	    "subnet_mask",
	    "gateway",
    	    "port",
            "install_date",
            "status",
            "comment",
        ]

        widgets = {
            "install_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "address": forms.Textarea(
                attrs={"rows": 3}
            ),
            "comment": forms.Textarea(
                attrs={"rows": 3}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is None:
            return

        profile = getattr(
            user,
            "userprofile",
            None,
        )

        if profile and profile.is_region_admin:
            self.fields["region"].queryset = Region.objects.filter(
                id=profile.region_id
            )

        if profile and profile.is_bank_employee:

            self.fields["bank"].queryset = Bank.objects.filter(
                id=profile.bank_id
            )

            self.fields["region"].queryset = Region.objects.filter(
                id=profile.region_id
            )

            self.fields["status"].disabled = True

        if profile and profile.is_service_engineer:
            self.fields["bank"].disabled = True
            self.fields["region"].disabled = True
            self.fields["model"].disabled = True
            self.fields["serial_number"].disabled = True
            self.fields["inventory_number"].disabled = True

class TicketForm(forms.ModelForm):

    class Meta:
        model = Ticket

        fields = [
            "atm",
            "description",
            "bank_comment",
        ]

        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 4}
            ),
            "bank_comment": forms.Textarea(
                attrs={"rows": 3}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is None:
            return

        profile = getattr(user, "userprofile", None)

        if profile and profile.is_bank_employee:

            if profile.bank:
                self.fields["atm"].queryset = ATM.objects.filter(
                    bank=profile.bank,
                    region=profile.region,
                    status__in=[
                        "working",
                        "broken",
                        "repair",
                        "disabled",
                    ],
                ).order_by(
                    "city",
                    "address",
                )
            else:
                self.fields["atm"].queryset = ATM.objects.none()


class TicketAssignForm(forms.Form):

    engineer = forms.ModelChoiceField(
        queryset=User.objects.none(),
        empty_label="Выберите исполнителя",
    )

    def __init__(
        self,
        *args,
        region=None,
        current_user=None,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        engineers = User.objects.filter(
            userprofile__role="SERVICE_ENGINEER"
        )

        if region is not None:
            engineers = engineers.filter(
                userprofile__region=region
            )

        if (
            current_user
            and current_user.userprofile.is_region_admin
        ):
            engineers = engineers | User.objects.filter(
                pk=current_user.pk
            )

        self.fields["engineer"].queryset = engineers.distinct().order_by(
            "username"
        )
