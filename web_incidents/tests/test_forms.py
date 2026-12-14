from datetime import timedelta
from web_incidents.forms import IncidentForm, IncidentFilterForm
from web_incidents.models import Status


def test_date(visit_data, day):
    form = IncidentForm(
        {**visit_data, "scheduled_for": day - timedelta(days=2)}
    )
    assert not form.is_valid()
    assert "прошедшую" in form.errors["scheduled_for"][0]


def test_busy(visit, visit_data):
    form = IncidentForm(visit_data)
    assert not form.is_valid()
    assert "занят" in form.non_field_errors()[0]
    assert IncidentForm(visit_data, instance=visit).is_valid()
    visit.status = Status.CANCELLED
    visit.save()
    new = IncidentForm(visit_data)
    assert new.is_valid()
    assert new.cleaned_data["executor"] == visit.executor
    assert "user" not in new.fields


def test_bad_filters():
    form = IncidentFilterForm({"date": "32.13.26", "sort": "invalid"})
    assert not form.is_valid()
    assert set(form.errors) == {"date", "sort"}


def test_invalid_executor(db):
    form = IncidentFilterForm({"executor": "9" * 30})
    assert not form.is_valid()
    assert "executor" in form.errors
