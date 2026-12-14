import pytest
from django.db import IntegrityError, transaction
from web_incidents.models import Incident


def test_relations(visit, owner, worker):
    visit.refresh_from_db()
    assert visit.user.account == owner
    assert worker.incidents.get() == visit
    assert str(visit) == f"#{visit.pk}: Сеть"
    assert visit.urgent
    visit.priority = 1
    visit.save()
    visit.refresh_from_db()
    assert not visit.urgent


def test_database_conflict(visit, day, worker):
    with pytest.raises(IntegrityError), transaction.atomic():
        Incident.objects.create(
            title="Другой выезд",
            priority=2,
            user=visit.user,
            executor=worker,
            scheduled_for=day,
        )
    assert Incident.objects.count() == 1
