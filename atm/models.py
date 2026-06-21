from django.db import models


class ATM(models.Model):
    STATUS_CHOICES = [
        ("working", "Работает"),
        ("broken", "Неисправен"),
        ("repair", "В ремонте"),
        ("disabled", "Выведен"),
    ]

    bank = models.CharField(max_length=100)
    region = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    address = models.TextField()

    model = models.CharField(max_length=100)
    serial_number = models.CharField(max_length=100, unique=True)
    inventory_number = models.CharField(max_length=100)

    install_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="working"
    )

    comment = models.TextField(blank=True)

    def __str__(self):
        return f"{self.bank} | {self.serial_number}"

class Ticket(models.Model):
    STATUS_CHOICES = [
        ("new", "Новая"),
        ("in_progress", "В работе"),
        ("done", "Завершена"),
    ]

    atm = models.ForeignKey(
        ATM,
        on_delete=models.CASCADE
    )

    description = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="new"
    )

    def __str__(self):
        return f"Заявка #{self.id}"
