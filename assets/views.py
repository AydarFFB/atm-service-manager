from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Q

from atm.models import ATM, Region


@login_required
def atm_list(request):
    query = request.GET.get("q", "")
    region = request.GET.get("region", "")
    status = request.GET.get("status", "")
    atms = ATM.objects.all()
    
    if region:
        atms = atms.filter(region_id=region)

    if status:
        atms = atms.filter(status=status)
    if query:
        atms = atms.filter(
            Q(bank__icontains=query) |
            Q(city__icontains=query) |
            Q(address__icontains=query) |
            Q(serial_number__icontains=query) |
            Q(inventory_number__icontains=query)
        )

    atms = atms.order_by("bank", "city")

    context = {
    "atms": atms,
    "query": query,
    "regions": Region.objects.all(),
    "selected_region": region,
    "selected_status": status,
    }

    return render(request, "assets/atm_list.html", context)
