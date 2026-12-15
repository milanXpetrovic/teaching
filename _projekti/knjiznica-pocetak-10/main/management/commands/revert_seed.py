import json
from pathlib import Path

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Briše iz baze zapise navedene u zadanim fixture datotekama"

    def add_arguments(self, parser):
        parser.add_argument("fixtures", nargs="+", help="putanje do JSON datoteka")

    def handle(self, *args, **options):
        # datoteke obrađujemo obrnutim redom kako bi se ovisni zapisi brisali prvi
        for path in sorted(options["fixtures"], reverse=True):
            try:
                records = json.loads(Path(path).read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as e:
                raise CommandError(f"Ne mogu pročitati {path}: {e}")

            self.stdout.write(f"Poništavanje {path}")
            for record in reversed(records):
                model = apps.get_model(record["model"])  # npr. "main.author"
                deleted, _ = model.objects.filter(pk=record["pk"]).delete()
                status = "obrisan" if deleted else "nije pronađen"
                self.stdout.write(f"  {model.__name__}(pk={record['pk']}): {status}")
