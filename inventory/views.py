from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from atm.models import ATM


@login_required
def atm_list(request):
    atms = ATM.objects.all().order_by("bank", "city")

    return render(
        request,
        "inventory/atm_list.html",
        {
            "atms": atms,
        },
    )
