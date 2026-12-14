"""ПР13: страницы работают через Django ORM; старый JSON-слой сохранён."""

from django.conf import settings
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from incident_site.mixins import DataMixin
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


class IncidentListView(DataMixin, ListView):
    title_page = "Инциденты"
    template_name = "web_incidents/sql_list.html"
    context_object_name = "incidents"

    def get_queryset(self):
        self.form = IncidentFilterForm(self.request.GET or None)
        return self.form.apply(Incident.objects.all()).rows()

    def get_context_data(self, **kwargs):
        return super().get_context_data(form=self.form, **kwargs)


class IncidentDetailView(DataMixin, DetailView):
    queryset = Incident.objects.select_related("user", "executor")
    pk_url_kwarg = "incident_id"
    context_object_name = "incident"
    template_name = "web_incidents/incident_detail.html"


class VisitFormMixin(DataMixin):
    form_class = IncidentForm
    template_name = "web_incidents/form.html"

    def form_valid(self, form):
        try:
            with transaction.atomic():
                return super().form_valid(form)
        except IntegrityError:
            form.add_error(
                None,
                "Не удалось записать выезд. Проверьте доступность исполнителя.",
            )
            return self.form_invalid(form)


class IncidentCreateView(VisitFormMixin, CreateView):
    title_page = "Новый инцидент"


class IncidentUpdateView(VisitFormMixin, UpdateView):
    title_page = "Изменить инцидент"
    queryset = Incident.objects.active()


@require_POST
def cancel(request, pk):
    item = get_object_or_404(Incident, pk=pk)
    Incident.objects.active().filter(pk=pk).update(status=Status.CANCELLED)
    return redirect(item)
