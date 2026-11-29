from django.core.management.base import BaseCommand

from notifications.services import check_overdue_issues


class Command(BaseCommand):
    help = "Check for overdue issues and notify supervisors."

    def handle(self, *args, **options):
        total = check_overdue_issues()

        self.stdout.write(
            self.style.SUCCESS(
                f"Overdue check completed. Notifications created: {total}"
            )
        )