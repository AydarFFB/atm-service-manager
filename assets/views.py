from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .forms import ATMForm, TicketForm
from django.views.decorators.http import require_POST


from atm.models import ATM, Region, Ticket

@require_POST
def atm_archive(request, pk):
    atm = get_object_or_404(ATM, pk=pk)

    atm.status = "archived"
    atm.save()

    return redirect("atm_list")

@login_required
def atm_list(request):
    query = request.GET.get("q", "")
    region = request.GET.get("region", "")
    status = request.GET.get("status", "")
    atms = ATM.objects.exclude(status="archived")
    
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

    paginator = Paginator(atms, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "atms": page_obj,
        "page_obj": page_obj,
        "query": query,
        "regions": Region.objects.all(),
        "selected_region": region,
        "selected_status": status,
    }

    return render(request, "assets/atm_list.html", context)

def atm_detail(request, pk):
    atm = get_object_or_404(ATM, pk=pk)

    context = {
        "atm": atm,
    }

    return render(request, "assets/atm_detail.html", context)

def atm_create(request):

    if request.method == "POST":

        form = ATMForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("atm_list")

    else:

        form = ATMForm()

    return render(
        request,
        "assets/atm_form.html",
        {
            "form": form,
            "title": "Добавить банкомат",
        },
    )

def atm_update(request, pk):
    atm = get_object_or_404(ATM, pk=pk)

    if request.method == "POST":
        form = ATMForm(request.POST, instance=atm)

        if form.is_valid():
            form.save()
            return redirect("atm_detail", pk=atm.pk)

    else:
        form = ATMForm(instance=atm)

    return render(
        request,
        "assets/atm_form.html",
        {
            "form": form,
            "title": "Редактировать банкомат",
        },
    )

def atm_archive_list(request):
    atms = ATM.objects.filter(status="archived")

    return render(
        request,
        "assets/atm_archive.html",
        {
            "atms": atms,
        },
    )


@login_required
def ticket_list(request):
    tickets = Ticket.objects.select_related(
        "atm",
        "assigned_to"
    ).order_by("-created_at")

    return render(
        request,
        "assets/ticket_list.html",
        {
            "tickets": tickets,
        },
    )


@login_required
def ticket_create(request):

    if request.method == "POST":
        form = TicketForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("ticket_list")

    else:
        form = TicketForm()

    return render(
        request,
        "assets/ticket_form.html",
        {
            "form": form,
            "title": "Новая заявка",
        },
    )

@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(
        Ticket.objects.select_related(
            "atm",
            "assigned_to",
        ),
        pk=pk,
    )

    return render(
        request,
        "assets/ticket_detail.html",
        {
            "ticket": ticket,
        },
    )

@login_required
@require_POST
def ticket_status_update(request, pk):
    ticket = get_object_or_404(
        Ticket.objects.select_related("atm", "assigned_to"),
        pk=pk,
    )

    profile = getattr(request.user, "userprofile", None)

    if profile is None:
        return redirect("ticket_detail", pk=ticket.pk)

    # Главный администратор — может всё
    if request.user.is_superuser or (profile and profile.is_super_admin):
        allowed = True

    # Региональный администратор — только заявки своего региона
    elif profile.is_region_admin:
        allowed = ticket.atm.region_id == profile.region_id

    # Инженер — только назначенные ему заявки
    elif profile.is_service_engineer:
        allowed = ticket.assigned_to_id == request.user.id

    else:
        allowed = False

    if not allowed:
        return redirect("ticket_detail", pk=ticket.pk)

    new_status = request.POST.get("status")

    allowed_statuses = {
        "new",
        "in_progress",
        "waiting",
        "done",
    }

    if new_status not in allowed_statuses:
        return redirect("ticket_detail", pk=ticket.pk)

    ticket.status = new_status

    if new_status == "done":
        from django.utils import timezone
        ticket.closed_at = timezone.now()
    else:
        ticket.closed_at = None

    ticket.save(
        update_fields=[
            "status",
            "closed_at",
            "updated_at",
        ]
    )

    return redirect("ticket_detail", pk=ticket.pk)

@login_required
@require_POST
def ticket_status_update(request, pk):
    ticket = get_object_or_404(
        Ticket.objects.select_related("atm", "assigned_to"),
        pk=pk,
    )

    profile = getattr(request.user, "userprofile", None)

    # Django Superuser — полный доступ
    if request.user.is_superuser:
        allowed = True

    # Главный администратор
    elif profile and profile.is_super_admin:
        allowed = True

    # Региональный администратор
    elif profile and profile.is_region_admin:
        allowed = ticket.atm.region_id == profile.region_id

    # Инженер
    elif profile and profile.is_service_engineer:
        allowed = ticket.assigned_to_id == request.user.id

    else:
        allowed = False

    if not allowed:
        return redirect("ticket_detail", pk=ticket.pk)

    new_status = request.POST.get("status")

    allowed_statuses = {
        "new",
        "in_progress",
        "waiting",
        "done",
    }

    if new_status not in allowed_statuses:
        return redirect("ticket_detail", pk=ticket.pk)

    ticket.status = new_status

    if new_status == "done":
        from django.utils import timezone
        ticket.closed_at = timezone.now()
    else:
        ticket.closed_at = None

    ticket.save(
        update_fields=[
            "status",
            "closed_at",
            "updated_at",
        ]
    )

    return redirect("ticket_detail", pk=ticket.pk)
