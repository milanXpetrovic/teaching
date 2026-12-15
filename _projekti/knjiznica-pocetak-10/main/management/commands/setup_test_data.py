import random

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from main.factories import AuthorFactory, BookFactory, PublisherFactory
from main.models import Author, Book, Publisher


class Command(BaseCommand):
    help = "Briše postojeće i generira nove testne podatke"

    def add_arguments(self, parser):
        parser.add_argument("--authors", type=int, default=10, help="broj autora")
        parser.add_argument("--books", type=int, default=100, help="broj knjiga")
        parser.add_argument("--publishers", type=int, default=5, help="broj izdavača")
        parser.add_argument("--keep", action="store_true", help="ne briši postojeće podatke")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["authors"] < 1 or options["publishers"] < 1:
            raise CommandError("Potreban je barem jedan autor i jedan izdavač.")

        if not options["keep"]:
            self.stdout.write("Brisanje starih podataka...")
            for model in [Book, Author, Publisher]:
                model.objects.all().delete()

        self.stdout.write("Stvaranje novih podataka...")
        publishers = PublisherFactory.create_batch(options["publishers"])
        authors = AuthorFactory.create_batch(options["authors"])

        for _ in range(options["books"]):
            BookFactory(author=random.choice(authors), publisher=random.choice(publishers))

        self.stdout.write(self.style.SUCCESS(
            f"Stvoreno {options['publishers']} izdavača, {options['authors']} autora "
            f"i {options['books']} knjiga."
        ))
