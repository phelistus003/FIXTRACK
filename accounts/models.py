
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):

    class Role(models.TextChoices):
        REPORTER = "REPORTER", "Reporter"
        SUPERVISOR = "SUPERVISOR", "Supervisor"
        TECHNICIAN = "TECHNICIAN", "Technician"
        ADMINISTRATOR = "ADMINISTRATOR", "Administrator"

    admission_number = models.CharField(
        max_length=30,
        unique=True,
        null=True,
        blank=True
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.REPORTER
    )

    department = models.ForeignKey(
        "assets.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users"
    )

    def __str__(self):
        return f"{self.username} - {self.role}"
