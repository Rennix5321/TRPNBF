from django import forms
from django.db.models import Q
from django.utils import timezone

from .models import Executor, Incident, Status


def calendar_widget():
    return forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})


class IncidentFilterForm(forms.Form):
    ORDER = {
        "id": "id",
        "newest": "-created_at",
        "priority": "-priority",
        "title": "title",
    }
    q = forms.CharField(
        label="Текст обращения", required=False, max_length=100
    )
    author = forms.CharField(label="Автор", required=False, max_length=150)
    status = forms.ChoiceField(
        label="Статус", choices=[("", "Все"), *Status.choices], required=False
    )
    priority = forms.TypedChoiceField(
        label="Приоритет",
        choices=[("", "Любой"), (1, 1), (2, 2), (3, 3)],
        coerce=int,
        required=False,
    )
    executor = forms.ModelChoiceField(
        label="Исполнитель", queryset=Executor.objects.all(), required=False
    )
    date = forms.DateField(
        label="Дата выезда", widget=calendar_widget(), required=False
    )
    sort = forms.ChoiceField(
        label="Порядок",
        choices=[
            ("id", "По номеру"),
            ("newest", "Сначала новые"),
            ("priority", "По приоритету"),
            ("title", "По названию"),
        ],
        required=False,
    )

    def apply(self, qs):
        if not self.is_bound:
            return qs
        if not self.is_valid():
            return qs.none()
        data = self.cleaned_data
        if data["q"]:
            qs = qs.filter(
                Q(title__icontains=data["q"])
                | Q(description__icontains=data["q"])
            )
        if data["author"]:
            qs = qs.filter(user__name__icontains=data["author"])
        for key in ("status", "priority", "executor"):
            if data[key]:
                qs = qs.filter(**{key: data[key]})
        if data["date"]:
            qs = qs.for_date(data["date"])
        return qs.order_by(self.ORDER.get(data["sort"], "id"), "pk")


class IncidentForm(forms.ModelForm):
    scheduled_for = forms.DateField(
        label="Дата выезда", widget=calendar_widget()
    )
    executor = forms.ModelChoiceField(
        label="Исполнитель", queryset=Executor.objects.all()
    )

    class Meta:
        model = Incident
        fields = [
            "title",
            "description",
            "priority",
            "user",
            "executor",
            "scheduled_for",
        ]
        labels = {
            "title": "Тема",
            "description": "Описание",
            "priority": "Приоритет (1–3)",
            "user": "Автор",
        }
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean_scheduled_for(self):
        day = self.cleaned_data["scheduled_for"]
        if day < timezone.localdate():
            raise forms.ValidationError(
                "Нельзя назначить выезд на прошедшую дату."
            )
        return day

    def clean(self):
        data = super().clean()
        worker, day = data.get("executor"), data.get("scheduled_for")
        if worker and day:
            others = (
                Incident.objects.active().for_date(day).filter(executor=worker)
            )
            if others.exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError(
                    "На эту дату исполнитель уже занят."
                )
        return data
