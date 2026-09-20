from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.contrib import messages

from atm.models import (
    ATM,
    Ticket,
    TicketHistory,
    Region,
    Bank,
)
from .forms import ATMForm, TicketForm, TicketAssignForm
from .xlsx import export_atms, load_atm_workbook

def user_can_access_atm(user, atm):
    profile = getattr(user, "userprofile", None)

    if user.is_superuser or (profile and profile.is_super_admin):
        return True

    if not profile:
        return False

    if profile.is_region_admin or profile.is_service_engineer:
        return atm.region_id == profile.region_id

    if profile.is_bank_employee:
        return (
            profile.bank_id is not None
            and atm.bank_id == profile.bank_id
            and atm.region_id == profile.region_id
        )

    return False

@login_required
@require_POST
def atm_archive(request, pk):
    atm = get_object_or_404(
        ATM,
        pk=pk,
    )

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    if not user_can_access_atm(request.user, atm):
        return redirect("atm_list")

    # Банковский сотрудник не может архивировать ATM
    if profile and profile.is_bank_employee:
        return redirect(
            "atm_detail",
            pk=atm.pk,
        )

    atm.status = "archived"
    atm.save(
        update_fields=["status"],
    )

    return redirect("atm_list")

@login_required
def atm_export(request):
    profile = getattr(request.user, "userprofile", None)

    if not (
        request.user.is_superuser
        or (profile and profile.is_super_admin)
        or (profile and profile.is_region_admin)
    ):
        return redirect("atm_list")

    atms = ATM.objects.exclude(status="archived")

    if profile and profile.is_region_admin:
        atms = atms.filter(
            region_id=profile.region_id
        )

    atms = atms.select_related("bank", "region").order_by(
        "bank",
        "city",
    )

    workbook = export_atms(atms)

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="atms.xlsx"'
    )

    workbook.save(response)

    return response

@login_required
def atm_import(request):
    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    # Импорт разрешён SUPER_ADMIN и REGION_ADMIN
    if not (
        request.user.is_superuser
        or (profile and profile.is_super_admin)
        or (profile and profile.is_region_admin)
    ):
        return redirect("atm_list")

    if request.method != "POST":
        return redirect("atm_list")

    uploaded_file = request.FILES.get("file")

    if not uploaded_file:
        messages.error(
            request,
            "Выберите XLSX-файл.",
        )
        return redirect("atm_list")

    if not uploaded_file.name.lower().endswith(".xlsx"):
        messages.error(
            request,
            "Поддерживаются только XLSX-файлы.",
        )
        return redirect("atm_list")

    try:
        workbook = load_atm_workbook(uploaded_file)
        worksheet = workbook.active

        headers = [
            cell.value
            for cell in worksheet[1]
        ]

        if headers != [
            "ID",
            "Region",
            "Bank",
            "Model",
            "SN",
            "TID",
            "Tuman",
            "Manzil",
            "Kenglik (lat)",
            "Uzunlik (lng)",
            "IP-адрес",
            "Маска подсети",
            "Основной шлюз",
            "Port",
            "Install date",
            "Status",
            "Comment",
        ]:
            messages.error(
                request,
                "Неверный формат XLSX-файла.",
            )
            return redirect("atm_list")

        imported = 0
        updated = 0
        errors = []

        for row_number, row in enumerate(
            worksheet.iter_rows(
                min_row=2,
                values_only=True,
            ),
            start=2,
        ):
            if not any(
                value is not None
                for value in row
            ):
                continue

            (
                atm_id,
                region_name,
                bank_name,
                model,
                serial_number,
                tid,
                district,
                address,
                latitude,
                longitude,
                ip_address,
                subnet_mask,
                gateway,
                port,
                install_date,
                status,
                comment,
            ) = row

            try:
                region = Region.objects.get(
                    name=str(region_name).strip()
                )

                bank = Bank.objects.get(
                    name=str(bank_name).strip()
                )

                if profile and profile.is_region_admin:
                    if region.id != profile.region_id:
                        raise ValueError(
                            "ATM находится вне вашего региона."
                        )

                if not serial_number:
                    raise ValueError(
                        "Не указан SN."
                    )

                if atm_id:
                    atm = ATM.objects.filter(
                        pk=int(atm_id)
                    ).first()

                    if not atm:
                        raise ValueError(
                            f"ATM с ID {atm_id} не найден."
                        )

                    if profile and profile.is_region_admin:
                        if atm.region_id != profile.region_id:
                            raise ValueError(
                                "Нет доступа к этому ATM."
                            )

                    atm.region = region
                    atm.bank = bank
                    atm.model = model
                    atm.serial_number = serial_number
                    atm.tid = tid or ""
                    atm.district = district or ""
                    atm.address = address or ""
                    atm.latitude = latitude
                    atm.longitude = longitude
                    atm.ip_address = ip_address
                    atm.subnet_mask = subnet_mask
                    atm.gateway = gateway
                    atm.port = port
                    atm.install_date = install_date
                    atm.status = status or "working"
                    atm.comment = comment or ""

                    atm.save()
                    updated += 1

                else:
                    if ATM.objects.filter(
                        serial_number=serial_number
                    ).exists():
                        raise ValueError(
                            f"ATM с SN {serial_number} уже существует."
                        )

                    ATM.objects.create(
                        region=region,
                        bank=bank,
                        model=model,
                        serial_number=serial_number,
                        tid=tid or "",
                        district=district or "",
                        address=address or "",
                        latitude=latitude,
                        longitude=longitude,
                        ip_address=ip_address,
                        subnet_mask=subnet_mask,
                        gateway=gateway,
                        port=port,
                        install_date=install_date,
                        status=status or "working",
                        comment=comment or "",
                    )

                    imported += 1

            except Exception as exc:
                errors.append(
                    f"Строка {row_number}: {exc}"
                )

        if imported or updated:
            messages.success(
                request,
                (
                    f"Импорт завершён. "
                    f"Создано: {imported}, "
                    f"обновлено: {updated}."
                ),
            )

        for error in errors:
            messages.error(
                request,
                error,
            )

    except Exception as exc:
        messages.error(
            request,
            f"Ошибка обработки XLSX: {exc}",
        )

    return redirect("atm_list")

@login_required
def atm_list(request):
    query = request.GET.get("q", "")
    region = request.GET.get("region", "")
    status = request.GET.get("status", "")
    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    atms = ATM.objects.exclude(
        status="archived"
    )

    if profile and profile.is_region_admin:
        atms = atms.filter(
            region_id=profile.region_id
        )

    elif profile and profile.is_service_engineer:
        atms = atms.filter(
            region_id=profile.region_id
        )

    elif profile and profile.is_bank_employee:
        if not profile.bank:
            atms = atms.none()
        else:
            atms = atms.filter(
                bank_id=profile.bank_id,
                region_id=profile.region_id,
            )

    elif not (
        request.user.is_superuser
        or (profile and profile.is_super_admin)
    ):
        atms = atms.none()

    if region:
        atms = atms.filter(region_id=region)

    if status:
        atms = atms.filter(status=status)
    if query:
        atms = atms.filter(
            Q(bank__name__icontains=query) |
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

@login_required
def atm_detail(request, pk):
    atm = get_object_or_404(
        ATM,
        pk=pk,
    )

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    if not user_can_access_atm(request.user, atm):
        return redirect("atm_list")

    return render(
        request,
        "assets/atm_detail.html",
        {
            "atm": atm,
        },
    )



@login_required
def atm_create(request):
    profile = getattr(request.user, "userprofile", None)

    if not (
        request.user.is_superuser
        or (profile and profile.is_super_admin)
        or (profile and profile.is_region_admin)
    ):
        return redirect("atm_list")

    # Банковский сотрудник не управляет ATM
    if profile and profile.is_bank_employee:
        return redirect("atm_list")

    if request.method == "POST":
        form = ATMForm(request.POST, user=request.user)

        if form.is_valid():
            form.save()
            return redirect("atm_list")
    else:
        form = ATMForm(user=request.user)

    return render(
        request,
        "assets/atm_form.html",
        {
            "form": form,
            "title": "Добавить банкомат",
        },
    )
@login_required
def atm_update(request, pk):
    atm = get_object_or_404(
        ATM,
        pk=pk,
    )

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )


    if not user_can_access_atm(request.user, atm):
        return redirect("atm_list")

    # Архивировать ATM могут только SUPER_ADMIN и REGION_ADMIN.
    if not (
        request.user.is_superuser
        or (profile and profile.is_super_admin)
        or (profile and profile.is_region_admin)
    ):
        return redirect(
            "atm_detail",
            pk=atm.pk,
        )

    if request.method == "POST":
        form = ATMForm(
            request.POST,
            instance=atm,
            user=request.user,
        )

        if form.is_valid():
            if profile.is_service_engineer:
                form.instance.bank = atm.bank
                form.instance.region = atm.region
                form.instance.model = atm.model
                form.instance.serial_number = atm.serial_number
                form.instance.inventory_number = atm.inventory_number

            form.save()

            return redirect(
                "atm_detail",
                pk=atm.pk,
            )

    else:
        form = ATMForm(
            instance=atm,
            user=request.user,
        )

    return render(
        request,
        "assets/atm_form.html",
        {
            "form": form,
            "title": "Редактировать банкомат",
        },
    )


@login_required
def atm_archive_list(request):
    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    atms = ATM.objects.filter(
        status="archived"
    )

    if profile and profile.is_region_admin:
        atms = atms.filter(
            region_id=profile.region_id
        )
    elif profile and profile.is_service_engineer:
        atms = atms.filter(
            region_id=profile.region_id
        )
    elif profile and profile.is_bank_employee:
        if not profile.bank:
            atms = atms.none()
        else:
            atms = atms.filter(
                bank=profile.bank,
                region=profile.region,
            )
    elif not (
        request.user.is_superuser
        or (profile and profile.is_super_admin)
    ):
        atms = atms.none()

    return render(
        request,
        "assets/atm_archive.html",
        {
            "atms": atms,
        },
    )

@login_required
def ticket_list(request):

    profile = getattr(request.user, "userprofile", None)

    tickets = Ticket.objects.select_related(
        "atm",
        "atm__region",
        "assigned_to",
        "created_by",
        "closed_by",
    ).order_by("-created_at")

    # =========================================================
    # ПРАВА ДОСТУПА
    # =========================================================

    # Главный администратор — все заявки
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        pass

    # Начальник региона — только заявки своего региона
    elif profile and profile.is_region_admin:
        tickets = tickets.filter(
            atm__region_id=profile.region_id
        )

    # Сервисный инженер — заявки, назначенные ему,
    # либо доступные для взятия в его регионе
    elif profile and profile.is_service_engineer:
        tickets = tickets.filter(
            Q(assigned_to=request.user)
            |
            Q(
                assigned_to__isnull=True,
                atm__region_id=profile.region_id,
            )
        )

    # Сотрудник банка — только заявки, созданные им
    elif profile and profile.is_bank_employee:
        tickets = tickets.filter(
            created_by=request.user
        )

    # Пользователь без профиля — ничего
    else:
        tickets = tickets.none()

    # =========================================================
    # ПОИСК
    # =========================================================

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

    # =========================================================
    # СТАТУС
    # =========================================================

    status = request.GET.get("status", "").strip()

    if status in {
        "new",
        "in_progress",
        "waiting",
        "done",
    }:
        tickets = tickets.filter(status=status)

    # =========================================================
    # РЕГИОН
    # =========================================================

    region_id = request.GET.get("region", "").strip()

    if region_id.isdigit():
        tickets = tickets.filter(
            atm__region_id=int(region_id)
        )

    # =========================================================
    # ИНЖЕНЕР
    # =========================================================

    engineer_id = request.GET.get("engineer", "").strip()

    if engineer_id.isdigit():
        tickets = tickets.filter(
            assigned_to_id=int(engineer_id)
        )

    # =========================================================
    # ДАТА СОЗДАНИЯ
    # =========================================================

    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()

    if date_from:
        tickets = tickets.filter(
            created_at__date__gte=date_from
        )

    if date_to:
        tickets = tickets.filter(
            created_at__date__lte=date_to
        )

    # =========================================================
    # ПАГИНАЦИЯ
    # =========================================================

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

    profile = getattr(request.user, "userprofile", None)

    if request.method == "POST":
        form = TicketForm(
            request.POST,
            user=request.user,
        )

        if form.is_valid():
            ticket = form.save(commit=False)

            # Сотрудник банка может создавать заявки
            # только на ATM своего банка и своего региона.
            if profile and profile.is_bank_employee:
                if not profile.bank:
                    return redirect("ticket_list")

                if (
                    ticket.atm.bank_id != profile.bank_id
                    or ticket.atm.region_id != profile.region_id
                ):
                    return redirect("ticket_list")

            # Автор заявки
            ticket.created_by = request.user

            # Новая заявка всегда начинается со статуса "new"
            ticket.status = "new"

            # Заявка создаётся без назначенного инженера
            ticket.assigned_to = None

            ticket.save()

            # История создания
            TicketHistory.objects.create(
                ticket=ticket,
                user=request.user,
                action="created",
                old_value="",
                new_value="new",
            )

            return redirect(
                "ticket_detail",
                pk=ticket.pk,
            )

    else:
        form = TicketForm(
            user=request.user,
        )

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

    profile = getattr(request.user, "userprofile", None)

    ticket = get_object_or_404(
        Ticket.objects.select_related(
            "atm",
            "atm__region",
            "assigned_to",
            "created_by",
            "closed_by",
        ),
        pk=pk,
    )

    # =========================================================
    # ПРОВЕРКА ДОСТУПА
    # =========================================================

    # Главный администратор
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        allowed = True

    # Начальник региона
    elif profile and profile.is_region_admin:
        allowed = (
            ticket.atm.region_id == profile.region_id
        )

    # Инженер
    elif profile and profile.is_service_engineer:
        allowed = (
            ticket.assigned_to_id == request.user.id
            or (
                ticket.assigned_to_id is None
                and ticket.atm.region_id == profile.region_id
            )
        )

    # Сотрудник банка
    elif profile and profile.is_bank_employee:
        allowed = (
            ticket.created_by_id == request.user.id
        )

    else:
        allowed = False

    if not allowed:
        return redirect("ticket_list")

    # =========================================================
    # ФОРМА НАЗНАЧЕНИЯ
    # =========================================================

    assign_form = None

    # Главный админ
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        assign_form = TicketAssignForm()

    # Начальник региона
    # Начальник региона
    elif profile and profile.is_region_admin:

        if ticket.atm.region_id == profile.region_id:

            assign_form = TicketAssignForm(
                region=ticket.atm.region,
                current_user=request.user,
            )

    # =========================================================
    # ИСТОРИЯ
    # =========================================================

    history = ticket.history.select_related(
        "user"
    ).all()

    return render(
        request,
        "assets/ticket_detail.html",
        {
            "ticket": ticket,
            "assign_form": assign_form,
            "history": history,
        },
    )

@login_required
@require_POST
def ticket_status_update(request, pk):
    ticket = get_object_or_404(
        Ticket,
        pk=pk,
    )

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    # Только главный администратор
    if not (
        request.user.is_superuser
        or (profile and profile.is_super_admin)
    ):
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )
    
       # Закрытую заявку повторно открыть нельзя
    if ticket.status == "done":
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    new_status = request.POST.get("status")

    allowed_statuses = {
        "new",
        "in_progress",
        "waiting",
        "done",
    }

    if new_status not in allowed_statuses:
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    old_status = ticket.status

    # Если статус фактически не изменился,
    # ничего в историю не записываем.
    if old_status == new_status:
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    ticket.status = new_status

    ticket.save(
        update_fields=[
            "status",
            "updated_at",
        ]
    )

    TicketHistory.objects.create(
        ticket=ticket,
        user=request.user,
        action="status_changed",
        old_value=old_status,
        new_value=new_status,
    )

    return redirect(
        "ticket_detail",
        pk=ticket.pk,
    )

@login_required
@require_POST
def ticket_assign(request, pk):
    ticket = get_object_or_404(
        Ticket.objects.select_related(
            "atm",
            "atm__region",
            "assigned_to",
        ),
        pk=pk,
    )

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    # Главный администратор — может назначать любую заявку
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        form = TicketAssignForm(request.POST)

    # Начальник региона — только заявки своего региона
    elif profile and profile.is_region_admin:

        if ticket.atm.region_id != profile.region_id:
            return redirect(
                "ticket_detail",
                pk=ticket.pk,
            )

        form = TicketAssignForm(
            request.POST,
            region=ticket.atm.region,
            current_user=request.user,
        )

    # Остальные назначать не могут
    else:
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    if form.is_valid():

        engineer = form.cleaned_data["engineer"]
        old_engineer = ticket.assigned_to

        ticket.assigned_to = engineer

        ticket.save(
            update_fields=[
                "assigned_to",
                "updated_at",
            ]
        )

        TicketHistory.objects.create(
            ticket=ticket,
            user=request.user,
            action="assigned",
            old_value=(
                old_engineer.username
                if old_engineer
                else ""
            ),
            new_value=engineer.username,
        )

    return redirect(
        "ticket_detail",
        pk=ticket.pk,
    )


@login_required
@require_POST
def ticket_take(request, pk):

    ticket = get_object_or_404(
        Ticket.objects.select_related(
            "atm",
            "atm__region",
            "assigned_to",
        ),
        pk=pk,
    )

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    # =========================================================
    # НАЧАЛЬНЫЙ АДМИН
    # =========================================================

    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    # =========================================================
    # НАЧАЛЬНИК РЕГИОНА И СЕРВИСНЫЙ ИНЖЕНЕР
    # =========================================================

    if not (
        profile
        and profile.is_service_engineer
    ):
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    # Только заявки своего региона
    if ticket.atm.region_id != profile.region_id:
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    # Принять можно только свободную новую заявку
    if ticket.assigned_to_id is not None:
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    if ticket.status != "new":
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    # Назначаем заявку текущему пользователю
    ticket.assigned_to = request.user

    # Автоматически переводим в работу
    ticket.status = "in_progress"

    ticket.save(
        update_fields=[
            "assigned_to",
            "status",
            "updated_at",
        ]
    )

    # История назначения
    TicketHistory.objects.create(
        ticket=ticket,
        user=request.user,
        action="assigned",
        old_value="",
        new_value=request.user.username,
    )

    # История изменения статуса
    TicketHistory.objects.create(
        ticket=ticket,
        user=request.user,
        action="status_changed",
        old_value="new",
        new_value="in_progress",
    )

    return redirect(
        "ticket_detail",
        pk=ticket.pk,
    )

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

    profile = getattr(
        request.user,
        "userprofile",
        None,
    )

    # Главный администратор — может закрыть любую заявку
    if request.user.is_superuser or (
        profile and profile.is_super_admin
    ):
        allowed = True


    # Инженер — только назначенную ему заявку
    elif profile and profile.is_service_engineer:
        allowed = (
            ticket.assigned_to_id
            == request.user.id
        )

    # Банк закрывать не может
    else:
        allowed = False

    if not allowed:
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    # Уже закрыта
    if ticket.status == "done":
        return redirect(
            "ticket_detail",
            pk=ticket.pk,
        )

    from django.utils import timezone

    old_status = ticket.status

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

    TicketHistory.objects.create(
        ticket=ticket,
        user=request.user,
        action="closed",
        old_value=old_status,
        new_value="done",
    )

    return redirect(
        "ticket_detail",
        pk=ticket.pk,
    )

