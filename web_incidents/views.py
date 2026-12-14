"""ПР9: страницы работают через Django ORM; старый JSON-слой сохранён."""

from django.conf import settings
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from .forms import IncidentFilterForm, IncidentForm
from django.shortcuts import get_object_or_404, render
from incidents import find_incident_by_id
from storage import load_incidents
from datetime import date
from django.utils import timezone
from .models import Incident, Executor, Status, available_executors


def incident_list(request):
    # Историческая страница ПР6 для сравнения исходного JSON и ORM.
    items = load_incidents(settings.INCIDENTS_FILE)
    return render(
        request,
        "web_incidents/incident_list.html",
        {"incidents": items, "page_title": "Инциденты JSON"},
    )


def json_detail(request, incident_id):
    item = find_incident_by_id(
        load_incidents(settings.INCIDENTS_FILE), incident_id
    )
    if not item:
        return render(
            request, "web_incidents/incident_missing.html", status=404
        )
    return render(
        request,
        "web_incidents/incident_detail.html",
        {"incident": item, "archive": True},
    )


def executors(request):
    try:
        day = date.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        day = timezone.localdate()
    return render(
        request,
        "web_incidents/executors.html",
        {"day": day, "executors": available_executors(day)},
    )


def executor_detail(request, slug):
    worker = get_object_or_404(Executor, slug=slug)
    return render(
        request,
        "web_incidents/executor.html",
        {"worker": worker, "workload": worker.incidents.active().count()},
    )


def incident_detail(request, incident_id):
    # Детальная страница теперь использует ORM; источник ПР7 больше не нужен.
    incident = get_object_or_404(
        Incident.objects.select_related("user", "executor"), pk=incident_id
    )
    return render(
        request,
        "web_incidents/incident_detail.html",
        {"incident": incident, "page_title": incident.title},
    )


def sql_incident_list(request):
    # URL ПР7 оставлен совместимым; реализация ПР9 на ORM.
    qs = (
        Incident.objects.select_related("user", "executor")
        .order_by("id")
        .rows()
    )
    page = Paginator(qs, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "web_incidents/sql_list.html",
        {"incidents": page, "page_obj": page, "page_title": "Инциденты ORM"},
    )


def sql_search(request):
    form = IncidentFilterForm(request.GET or None)
    qs = form.apply(Incident.objects.all()).rows()
    page = Paginator(qs, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "web_incidents/sql_search.html",
        {
            "form": form,
            "incidents": page,
            "page_obj": page,
            "page_title": "Поиск инцидентов",
        },
    )


def edit(request, pk=None):
    item = (
        get_object_or_404(Incident.objects.active(), pk=pk)
        if pk is not None
        else None
    )
    form = IncidentForm(
        request.POST if request.method == "POST" else None, instance=item
    )
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                return redirect(form.save())
        except IntegrityError:
            form.add_error(
                None,
                "Не удалось записать выезд. Проверьте доступность исполнителя.",
            )
    return render(
        request,
        "web_incidents/form.html",
        {
            "form": form,
            "page_title": "Изменить инцидент" if item else "Новый инцидент",
        },
    )


@require_POST
def cancel(request, pk):
    item = get_object_or_404(Incident, pk=pk)
    Incident.objects.active().filter(pk=pk).update(status=Status.CANCELLED)
    return redirect(item)
