from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from accounts.models import User


class Command(BaseCommand):
    help = "Создать группу аналитиков и добавить демонстрационную запись без пароля"

    def handle(self, *args, **options):
        role, _ = Group.objects.get_or_create(name="Аналитики")
        permission = Permission.objects.get(
            content_type__app_label="web_incidents", codename="view_authors"
        )
        role.permissions.add(permission)
        demo, created = User.objects.get_or_create(username="demo_analyst")
        if created:
            demo.set_unusable_password()
            demo.save()
        if not demo.has_usable_password():
            demo.groups.add(role)
        self.stdout.write("Группа аналитиков настроена")
