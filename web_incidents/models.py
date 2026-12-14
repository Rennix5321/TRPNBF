"""Модели ORM инцидентов. Не путать с консольными классами models/."""

import uuid
from django.conf import settings

from django.db import models
from django.db.models import F, Q
from django.urls import reverse
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class IncidentUser(models.Model):
    account = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="author",
    )
    name = models.CharField(max_length=150, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Executor(models.Model):
    slug = models.SlugField(unique=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("web_incidents:executor", kwargs={"slug": self.slug})


class IncidentQuerySet(models.QuerySet):
    def owned_by(self, account):
        return self.filter(user__account=account)

    def active(self):
        return self.filter(status__in=ACTIVE)

    def cancelled(self):
        return self.filter(status=Status.CANCELLED)

    def completed(self):
        return self.filter(status__in=[Status.RESOLVED, Status.CLOSED])

    def for_date(self, day):
        return self.filter(scheduled_for=day)

    def rows(self):
        return self.annotate(
            author_name=F("user__name"), executor_name=F("executor__name")
        ).values(
            "id",
            "title",
            "priority",
            "status",
            "author_name",
            "executor_name",
            "scheduled_for",
        )


class Status(models.TextChoices):
    NEW = "Новый", "Новый"
    WORKING = "В работе", "В работе"
    RESOLVED = "Решен", "Решен"
    CLOSED = "Закрыт", "Закрыт"
    CANCELLED = "Отменён", "Отменён"


ACTIVE = (Status.NEW, Status.WORKING)


def available_executors(day):
    busy = Incident.objects.active().for_date(day).exclude(executor=None)
    return Executor.objects.exclude(pk__in=busy.values("executor_id"))


class Incident(models.Model):
    objects = IncidentQuerySet.as_manager()
    scheduled_for = models.DateField("Дата выезда", null=True, blank=True)
    urgent = models.GeneratedField(
        expression=Q(priority=3),
        output_field=models.BooleanField(),
        db_persist=True,
    )

    def get_absolute_url(self):
        return reverse("web_incidents:incident_detail", args=[self.pk])

    @property
    def priority_name(self):
        return {1: "Низкий", 2: "Средний", 3: "Высокий"}[self.priority]

    title = models.CharField(max_length=255)
    description = models.TextField()
    user = models.ForeignKey(
        IncidentUser, on_delete=models.PROTECT, related_name="incidents"
    )
    executor = models.ForeignKey(
        Executor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="incidents",
    )
    priority = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3)]
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NEW
    )
    # В исходном JSON дата хранится строкой ISO; DateTimeField обеспечивает
    # корректную сортировку и работу с датами через ORM.
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["id"]
        permissions = [("view_authors", "Просмотр статистики по авторам")]
        constraints = [
            models.UniqueConstraint(
                fields=["executor", "scheduled_for"],
                condition=Q(status__in=ACTIVE),
                name="unique_active_visit",
            )
        ]

    @property
    def is_active(self):
        return self.status in ACTIVE

    def __str__(self):
        return f"#{self.pk}: {self.title}"
