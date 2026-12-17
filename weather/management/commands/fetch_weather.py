from django.core.management.base import BaseCommand
from weather.services import fetch_and_store


class Command(BaseCommand):
    help = "Ambil data cuaca 90 hari terakhir untuk 5 kota dan simpan ke database"

    def handle(self, *args, **options):
        total = fetch_and_store(days=90)
        self.stdout.write(
            self.style.SUCCESS(f"Berhasil memproses {total} data cuaca harian.")
        )
