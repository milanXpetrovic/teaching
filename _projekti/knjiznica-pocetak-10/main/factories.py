from datetime import timedelta

import factory
from factory.django import DjangoModelFactory
from faker import Faker

from main.models import Author, Book, Publisher

fake = Faker("hr_HR")


class PublisherFactory(DjangoModelFactory):
    class Meta:
        model = Publisher
        django_get_or_create = ("name",)

    name = factory.Faker("company", locale="hr_HR")
    address = factory.Faker("street_address", locale="hr_HR")
    city = factory.Faker("city", locale="hr_HR")
    country = "Hrvatska"
    website = factory.Faker("url")


class AuthorFactory(DjangoModelFactory):
    class Meta:
        model = Author

    name = factory.Faker("name", locale="hr_HR")
    address = factory.Faker("street_address", locale="hr_HR")
    city = factory.Faker("city", locale="hr_HR")
    country = factory.Faker("country", locale="hr_HR")
    date_of_birth = factory.Faker("date_between", start_date="-90y", end_date="-20y")
    date_of_death = factory.LazyAttribute(
        lambda o: o.date_of_birth + timedelta(days=365 * 70)
    )


class BookFactory(DjangoModelFactory):
    class Meta:
        model = Book

    title = factory.LazyFunction(lambda: fake.sentence(nb_words=4).rstrip("."))
    abstract = factory.Faker("paragraph", nb_sentences=5)
    author = factory.SubFactory(AuthorFactory)
    publisher = factory.SubFactory(PublisherFactory)
    publication_date = factory.Faker("date_between", start_date="-30y", end_date="today")
