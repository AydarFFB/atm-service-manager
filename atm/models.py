from django.db import models
from django.contrib.auth.models import User


class Region(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True
    )

    manager = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_region"
    )

    def __str__(self):
        return self.name


SUPER_ADMIN = "SUPER_ADMIN"
REGION_ADMIN = "REGION_ADMIN"
SERVICE_ENGINEER = "SERVICE_ENGINEER"
BANK_EMPLOYEE = "BANK_EMPLOYEE"

ROLE_CHOICES = [
    (SUPER_ADMIN, "Главный администратор"),
    (REGION_ADMIN, "Начальник региона"),
    (SERVICE_ENGINEER, "Сервисный инженер"),
    (BANK_EMPLOYEE, "Сотрудник банка"),
]

class Bank(models.Model):
    name = models.CharField(
        max_length=150,
        unique=True
    )

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT
    )

    bank = models.ForeignKey(
        Bank,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES
    )

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_super_admin(self):
        return self.role == SUPER_ADMIN

    @property
    def is_region_admin(self):
        return self.role == REGION_ADMIN

    @property
    def is_service_engineer(self):
        return self.role == SERVICE_ENGINEER

    @property
    def is_bank_employee(self):
        return self.role == BANK_EMPLOYEE


class ATM(models.Model):
    STATUS_CHOICES = [
        ("working", "Работает"),
        ("broken", "Неисправен"),
        ("repair", "В ремонте"),
        ("disabled", "Выведен"),
        ("archived", "Архив"),
    ]

    bank = models.ForeignKey(
        Bank,
        on_delete=models.PROTECT
    )

    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT
    )

    city = models.CharField(max_length=100)
    address = models.TextField()

    model = models.CharField(max_length=100)

    serial_number = models.CharField(
        max_length=100,
        unique=True
    )

    inventory_number = models.CharField(
        max_length=100
    )

    tid = models.CharField(
        max_length=100,
        blank=True,
    )

    district = models.CharField(
        max_length=100,
        blank=True,
    )

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    subnet_mask = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    gateway = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    port = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    install_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="working"
    )

    comment = models.TextField(
        blank=True
    )

    def __str__(self):
        return f"{self.bank} | {self.serial_number}"


class Ticket(models.Model):
    STATUS_CHOICES = [
        ("new", "Новая"),
        ("in_progress", "В работе"),
        ("waiting", "Ожидание"),
        ("done", "Завершена"),
    ]

    atm = models.ForeignKey(
        ATM,
        on_delete=models.CASCADE
    )

    # Пользователь, который создал заявку
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="created_tickets",
    )

    description = models.TextField()

    bank_comment = models.TextField(
        blank=True
    )

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets"
    )

    engineer_comment = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="new"
    )

    closed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    closed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="closed_tickets"
    )

    def __str__(self):
        return f"Заявка #{self.id}"


class TicketHistory(models.Model):

    ACTION_CHOICES = [
        ("created", "Создание"),
        ("assigned", "Назначение"),
        ("status_changed", "Изменение статуса"),
        ("closed", "Закрытие"),
        ("comment_changed", "Изменение комментария"),
    ]

    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name="history",
    )

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ticket_history",
    )

    action = models.CharField(
        max_length=30,
        choices=ACTION_CHOICES,
    )

    old_value = models.TextField(
        blank=True
    )

    new_value = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.ticket} — {self.get_action_display()}"


class Repair(models.Model):
    atm = models.ForeignKey(
        ATM,
        on_delete=models.CASCADE
    )

    repair_date = models.DateField()

    work_description = models.TextField()

    comment = models.TextField(
        blank=True
    )

    def __str__(self):
        return f"Repair #{self.id} - {self.atm.serial_number}"
