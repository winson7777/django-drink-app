
import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Create Django admin account from environment variables"

    def handle(self, *args, **options):
        User = get_user_model()

        username = os.environ.get("ADMIN_USERNAME")
        email = os.environ.get("ADMIN_EMAIL", "")
        password = os.environ.get("ADMIN_PASSWORD")

        if not username or not password:
            raise CommandError(
                "ADMIN_USERNAME and ADMIN_PASSWORD are required."
            )

        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": email}
        )

        if created:
            user.set_password(password)
            self.stdout.write(
                self.style.SUCCESS("Admin account created.")
            )
        else:
            self.stdout.write(
                self.style.WARNING("Admin account already exists.")
            )

        user.is_staff = True
        user.is_superuser = True
        user.save()
