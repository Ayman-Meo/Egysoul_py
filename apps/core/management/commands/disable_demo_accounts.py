from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

from apps.accounts.models import User

DEMO_USERNAMES = (
    "supplier_demo",
    "supplier2_demo",
    "pharmacy_demo",
    "pharmacy2_demo",
)


class Command(BaseCommand):
    help = "Disable seeded local demo accounts before public deployment."

    def handle(self, *args, **options):
        if settings.DEPLOYMENT_MODE == "development":
            raise CommandError("Demo accounts can only be disabled outside development mode.")

        disabled = User.objects.filter(is_active=True).filter(
            Q(username__in=DEMO_USERNAMES) | Q(email__iendswith="@demo.test")
        ).update(is_active=False)
        self.stdout.write(f"Disabled {disabled} seeded demo account(s).")
