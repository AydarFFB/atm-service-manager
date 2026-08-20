from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator

from atm.models import ATM, Ticket, Region
from .forms import ATMForm, TicketForm, TicketAssignForm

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
        "atm__region",
        "assigned_to",
    ).order_by("-created_at")

    # Поиск
    query = request.GET.get("q", "").strip()

    if query:
        search_filter = (
            Q(description__icontains=query)
            | Q(bank_comment__icontains=query)
            | Q(atm__serial_number__icontains=query)
            | Q(atm__inventory_number__icontains=query)
            | Q(atm__bank__icontains=query)
            | Q(atm__city__icontains=query)
            | Q(atm__address__icontains=query)
        )

        if query.isdigit():
            search_filter |= Q(pk=int(query))

        tickets = tickets.filter(search_filter)

    # Статус
    status = request.GET.get("status", "").strip()

    if status in {"new", "in_progress", "waiting", "done"}:
        tickets = tickets.filter(status=status)

    # Регион
    region_id = request.GET.get("region", "").strip()

    if region_id.isdigit():
        tickets = tickets.filter(atm__region_id=int(region_id))

    # Инженер
    engineer_id = request.GET.get("engineer", "").strip()

    if engineer_id.isdigit():
        tickets = tickets.filter(assigned_to_id=int(engineer_id))

    # Дата создания
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()

    if date_from:
        tickets = tickets.filter(created_at__date__gte=date_from)

    if date_to:
        tickets = tickets.filter(created_at__date__lte=date_to)

    # Пагинация

    paginator = Paginator(tickets, 20)

    page_number = request.GET.get("page")

    page_obj = paginator.get_page(page_number)

    context = {
        "tickets": page_obj,
        "page_obj": page_obj,

        "query": query,
        "selected_status": status,
        "selected_region": region_id,
        "selected_engineer": engineer_id,
        "date_from": date_from,
        "date_to": date_to,

        "regions": Region.objects.all().order_by("name"),

        "engineers": User.objects.filter(
            userprofile__role="SERVICE_ENGINEER"
        ).order_by("username"),
    }

    return render(
        request,
        "assets/ticket_list.html",
        context,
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
            "atm__region",
            "assigned_to",
        ),
        pk=pk,
    )

    profile = getattr(request.user, "userprofile", None)

    assign_form = None

    # Главный админ
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        assign_form = TicketAssignForm()

    # Начальник региона
    elif profile and profile.is_region_admin:
        if ticket.atm.region_id == profile.region_id:
            assign_form = TicketAssignForm(
                region=ticket.atm.region,
            )

    return render(
        request,
        "assets/ticket_detail.html",
        {
            "ticket": ticket,
            "assign_form": assign_form,
        },
    )

@login_required
@require_POST
def ticket_status_update(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    profile = getattr(request.user, "userprofile", None)

    # Только главный администратор
    if not (
        request.user.is_superuser
        or (profile and profile.is_super_admin)
    ):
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

    ticket.save(
        update_fields=[
            "status",
            "updated_at",
        ]
    )

    return redirect("ticket_detail", pk=ticket.pk)

@login_required
@require_POST
def ticket_assign(request, pk):
    ticket = get_object_or_404(
        Ticket.objects.select_related("atm", "atm__region"),
        pk=pk,
    )

    profile = getattr(request.user, "userprofile", None)

    # Главный администратор
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        form = TicketAssignForm(request.POST)

    # Начальник региона
    elif profile and profile.is_region_admin:

        if ticket.atm.region_id != profile.region_id:
            return redirect("ticket_detail", pk=ticket.pk)

        form = TicketAssignForm(
            request.POST,
            region=ticket.atm.region,
        )

    else:
        return redirect("ticket_detail", pk=ticket.pk)

    if form.is_valid():
        ticket.assigned_to = form.cleaned_data["engineer"]

        ticket.save(
            update_fields=[
                "assigned_to",
                "updated_at",
            ]
        )

    return redirect("ticket_detail", pk=ticket.pk)


@login_required
@require_POST
def ticket_take(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    profile = getattr(request.user, "userprofile", None)

    # Только сервисный инженер
    if not (
        profile
        and profile.is_service_engineer
    ):
        return redirect("ticket_detail", pk=ticket.pk)

    # Только свой регион
    if ticket.atm.region_id != profile.region_id:
        return redirect("ticket_detail", pk=ticket.pk)

    # Уже назначенную заявку взять нельзя
    if ticket.assigned_to_id is not None:
        return redirect("ticket_detail", pk=ticket.pk)

    ticket.assigned_to = request.user

    ticket.save(
        update_fields=[
            "assigned_to",
            "updated_at",
        ]
    )

    return redirect("ticket_detail", pk=ticket.pk)

@login_required
@require_POST
def ticket_close(request, pk):
    ticket = get_object_or_404(
        Ticket.objects.select_related(
            "atm",
            "atm__region",
            "assigned_to",
        ),
        pk=pk,
    )

    profile = getattr(request.user, "userprofile", None)

    # Главный администратор — может закрыть любую заявку
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        allowed = True

    # Начальник региона — только заявки своего региона
    elif profile and profile.is_region_admin:
        allowed = ticket.atm.region_id == profile.region_id

    # Инженер — только назначенную ему заявку
    elif profile and profile.is_service_engineer:
        allowed = ticket.assigned_to_id == request.user.id

    else:
        allowed = False

    if not allowed:
        return redirect("ticket_detail", pk=ticket.pk)

    # Уже закрыта
    if ticket.status == "done":
        return redirect("ticket_detail", pk=ticket.pk)

    from django.utils import timezone

    ticket.status = "done"
    ticket.closed_at = timezone.now()
    ticket.closed_by = request.user

    ticket.save(
        update_fields=[
            "status",
            "closed_at",
            "closed_by",
            "updated_at",
        ]
    )

    return redirect("ticket_detail", pk=ticket.pk)
