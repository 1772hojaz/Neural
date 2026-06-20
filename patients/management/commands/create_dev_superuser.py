from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Create a development superuser (admin / NeuroVital123!)'

    def handle(self, *args, **options):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        username = 'admin'
        email = 'admin@example.com'
        password = 'NeuroVital123!'

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f"Superuser '{username}' already exists"))
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f"Created superuser: username={username} password={password}"))
