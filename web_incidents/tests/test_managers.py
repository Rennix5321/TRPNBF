from datetime import timedelta
import pytest
from web_incidents.models import Incident, Status, available_executors


@pytest.mark.parametrize(
    "status,expected",
    [
        (Status.NEW, "active"),
        (Status.WORKING, "active"),
        (Status.CLOSED, "completed"),
        (Status.RESOLVED, "completed"),
        (Status.CANCELLED, "cancelled"),
    ],
)
def test_status(visit, status, expected, day, worker):
    visit.status = status
    visit.save()
    for method in ["active", "completed", "cancelled"]:
        qs = getattr(Incident.objects.for_date(day), method)()
        assert list(qs) == ([visit] if method == expected else [])
    assert available_executors(day).filter(pk=worker.pk).exists() == (
        expected != "active"
    )
    assert not Incident.objects.for_date(day + timedelta(days=1)).exists()
