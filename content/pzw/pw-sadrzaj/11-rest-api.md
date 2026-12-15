---
author: Milan Petrović
title: "11. Razvoj REST API-ja pomoću Django REST frameworka"
layout: default
parent: PZW
nav_order: 11
has_children: false
has_toc: false
nav_exclude: false
---

# Razvoj REST API-ja pomoću Django REST frameworka
{: .no_toc }

## Što je REST API

Do sada je naša aplikacija vraćala HTML namijenjen ljudima u pregledniku. Mobilne aplikacije, JavaScript sučelja (React, Vue...) i drugi sustavi trebaju podatke u strojno čitljivom obliku, najčešće JSON-u. Sučelje preko kojeg ih dobivaju zove se **API** (engl. *Application Programming Interface*).

**REST** (engl. *Representational State Transfer*) je stil oblikovanja API-ja nad HTTP-om s nekoliko načela:

- Podaci su organizirani kao **resursi** s vlastitim adresama: `/api/books/` je kolekcija knjiga, `/api/books/7/` jedna knjiga.
- **HTTP metoda** određuje radnju nad resursom.
- **Statusni kod** govori kako je zahtjev završio.
- Poslužitelj ne pamti stanje klijenta između zahtjeva (engl. *stateless*): svaki zahtjev nosi sve potrebno, uključujući podatke za autentifikaciju.

| Metoda | Adresa | Radnja | Uspješan odgovor |
| ------ | ------ | ------ | ---------------- |
| `GET` | `/api/books/` | popis knjiga | `200 OK` |
| `POST` | `/api/books/` | stvaranje knjige | `201 Created` |
| `GET` | `/api/books/7/` | detalji knjige | `200 OK` |
| `PUT` | `/api/books/7/` | zamjena svih podataka knjige | `200 OK` |
| `PATCH` | `/api/books/7/` | izmjena dijela podataka | `200 OK` |
| `DELETE` | `/api/books/7/` | brisanje knjige | `204 No Content` |

Česti kodovi greške su `400 Bad Request` (neispravni podaci), `401 Unauthorized` (niste prijavljeni), `403 Forbidden` (nemate ovlast) i `404 Not Found`.

## API bez dodatnih paketa

Jednostavan API možemo napraviti i samim Djangom pomoću `JsonResponse`:

``` python
from django.http import JsonResponse

from main.models import Book


def api_books(request):
    books = Book.objects.select_related("author").values("id", "title", "author__name")
    return JsonResponse({"results": list(books)})
```

Za čitanje je to dovoljno, ali za pravi API trebali bismo ručno pisati provjeru ulaznih podataka, pretvorbu u model i natrag, autentifikaciju, ovlasti, straničenje i dokumentaciju. Sve to nudi **Django REST framework** (DRF).

## Instalacija i postavljanje

Nastavljamo s projektom `knjiznica` i modelima `Publisher`, `Author` i `Book` iz [poglavlja 7](07-genericki-pogledi.md) (s fotografijom autora iz [poglavlja 10](10-static-i-multimedija.md)). Postojeće aplikacije `main` ne mijenjamo: API ćemo smjestiti u zasebnu aplikaciju `api` koja koristi iste modele, pa HTML stranice i API rade nad istom bazom.

Da bi API imao što vratiti, baza treba sadržavati podatke. Ako je prazna, napunite je naredbom iz [poglavlja 9](09-testni-podaci-i-sijanje.md):

``` shell
$ python manage.py setup_test_data
```

Zatim instaliramo DRF i stvaramo aplikaciju:

``` shell
$ python -m pip install djangorestframework
$ python manage.py startapp api
```

DRF 3.18 podržava Django 5.2, 6.0 i 6.1. U `settings.py`:

``` python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "main",
    "api",
]
```

## Serializatori

**Serializator** pretvara objekte modela u Python rječnike (a zatim u JSON) i obrnuto: iz primljenog JSON-a provjerava podatke i stvara ili mijenja objekte. Ulogom je sličan `ModelForm` obrascu iz [poglavlja 8](08-obrasci-get-post-modelforms.md).

Datoteka `api/serializers.py`:

``` python
from django.utils import timezone
from rest_framework import serializers

from main.models import Author, Book, Publisher


class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = ["id", "name", "address", "city", "country", "website"]


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "address", "city", "country", "date_of_birth", "date_of_death", "photo"]


class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = Book
        fields = ["id", "title", "abstract", "author", "author_name", "publisher", "publication_date"]

    def validate_publication_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Datum izdanja ne može biti u budućnosti.")
        return value
```

Popis polja `fields` treba sadržavati sva obavezna polja modela (npr. `address` izdavača), inače bi se objekti stvoreni preko API-ja spremali s praznim vrijednostima. Polje `photo` serijalizira se kao adresa slike.

Polje `author` serijalizira se kao primarni ključ autora, a dodatno polje `author_name` samo za čitanje prikazuje i ime. Metoda `validate_<polje>()` odgovara metodi `clean_<polje>()` u obrascima.

Isprobajmo serializator u ljusci:

``` python
>>> from api.serializers import BookSerializer
>>> from main.models import Book
>>> s = BookSerializer(Book.objects.first())
>>> s.data
{'id': 1, 'title': '...', 'abstract': '...', 'author': 3, 'author_name': '...', 'publisher': 2, 'publication_date': '2011-05-03'}
>>> BookSerializer(Book.objects.all()[:3], many=True).data   # više objekata
```

I u drugom smjeru, iz podataka u objekt:

``` python
>>> s = BookSerializer(data={"title": "Nova knjiga", "author": 1, "publication_date": "2100-01-01"})
>>> s.is_valid()
False
>>> s.errors
{'publication_date': [ErrorDetail(string='Datum izdanja ne može biti u budućnosti.', code='invalid')]}
>>> s = BookSerializer(data={"title": "Nova knjiga", "author": 1, "publication_date": "2020-01-01"})
>>> s.is_valid()
True
>>> s.save()
<Book: Nova knjiga>
```

{: .zadatak-title }
> Zadatak 11.1 · Serializatori u ljusci
>
> 1. Instalirajte DRF, stvorite aplikaciju `api` i datoteku `api/serializers.py` iz primjera. Isprobajte serializator u ljusci na postojećoj knjizi i na novoj knjizi s datumom u budućnosti.
> 2. Dodajte u `BookSerializer` polje samo za čitanje `publisher_name` s imenom izdavača. Što se ispisuje za knjigu koja nema izdavača?
> 3. Dodajte u `AuthorSerializer` provjeru da datum smrti nije prije datuma rođenja. Budući da provjera ovisi o dva polja, koristite metodu `validate(self, data)` koja dobiva sve podatke odjednom (odgovara metodi `clean()` u obrascima).

<details class="rjesenje" markdown="block">
<summary>Rješenje zadatka 11.1</summary>

`api/serializers.py`
{: .datoteka }

``` python
class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "address", "city", "country", "date_of_birth", "date_of_death", "photo"]

    def validate(self, data):
        birth = data.get("date_of_birth")
        death = data.get("date_of_death")
        if birth and death and death < birth:
            raise serializers.ValidationError("Datum smrti ne može biti prije datuma rođenja.")
        return data


class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)
    publisher_name = serializers.CharField(source="publisher.name", read_only=True)

    class Meta:
        model = Book
        fields = [
            "id", "title", "abstract", "author", "author_name",
            "publisher", "publisher_name", "publication_date",
        ]
    # ...
```

Za knjigu bez izdavača `publisher_name` je `None`: DRF prekida dohvat `publisher.name` čim naiđe na `None`.

``` python
>>> from api.serializers import AuthorSerializer
>>> s = AuthorSerializer(data={"name": "Test", "date_of_birth": "1950-01-01", "date_of_death": "1900-01-01"})
>>> s.is_valid()
False
>>> s.errors
{'non_field_errors': [ErrorDetail(string='Datum smrti ne može biti prije datuma rođenja.', code='invalid')]}
```

Greške iz `validate()` ne pripadaju jednom polju, pa se nalaze pod ključem `non_field_errors`. Kod djelomične izmjene (`PATCH`) u `data` su samo poslana polja, pa bi potpuna provjera nedostajuću vrijednost uzela iz `self.instance`.

</details>

## Pogledi za API

DRF nudi više razina apstrakcije, od funkcija do potpuno automatskih skupova pogleda. Pogledat ćemo sve tri, a u projektu koristiti posljednju.

### Funkcijski pogled s dekoratorom `@api_view`

``` python
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from main.models import Book

from .serializers import BookSerializer


@api_view(["GET", "POST"])
def book_list(request):
    if request.method == "GET":
        books = Book.objects.select_related("author")
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

    serializer = BookSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)   # neispravni podaci: odgovor 400
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)
```

`request.data` sadrži tijelo zahtjeva bez obzira je li poslano kao JSON ili obrazac, a `Response` sam odabire format odgovora.

### Generički pogledi

Isto kao generički pogledi u [poglavlju 7](07-genericki-pogledi.md), samo za API:

``` python
from rest_framework import generics


class BookListCreate(generics.ListCreateAPIView):
    queryset = Book.objects.select_related("author")
    serializer_class = BookSerializer


class BookDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Book.objects.select_related("author")
    serializer_class = BookSerializer
```

``` python
path("books/", views.BookListCreate.as_view()),
path("books/<int:pk>/", views.BookDetail.as_view()),
```

### Skupovi pogleda (ViewSets) i usmjerivači

`ModelViewSet` u jednoj klasi objedinjuje sve radnje (popis, stvaranje, detalji, izmjena, brisanje), a **usmjerivač** (engl. *router*) sam stvara URL-ove. Datoteka `api/views.py`:

``` python
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from main.models import Author, Book, Publisher

from .serializers import AuthorSerializer, BookSerializer, PublisherSerializer


class PublisherViewSet(viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

    @action(detail=True)
    def books(self, request, pk=None):
        """Sve knjige zadanog autora: /api/authors/<pk>/books/"""
        author = self.get_object()
        serializer = BookSerializer(author.books.all(), many=True)
        return Response(serializer.data)


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.select_related("author", "publisher")
    serializer_class = BookSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "author__name"]
    ordering_fields = ["title", "publication_date"]
```

Datoteka `api/urls.py`:

``` python
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("publishers", views.PublisherViewSet)
router.register("authors", views.AuthorViewSet)
router.register("books", views.BookViewSet)

urlpatterns = router.urls
```

U `knjiznica/urls.py` dodajemo dvije adrese, a posluživanje medijskih datoteka iz [poglavlja 10](10-static-i-multimedija.md) ostaje:

``` python
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
    path("api-auth/", include("rest_framework.urls")),  # prijava za preglednik API-ja
    path("", include("main.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

Usmjerivač je stvorio sljedeće adrese:

| Adresa | Metode |
| ------ | ------ |
| `/api/` | `GET`: popis svih resursa |
| `/api/books/` | `GET`, `POST` |
| `/api/books/<pk>/` | `GET`, `PUT`, `PATCH`, `DELETE` |
| `/api/authors/<pk>/books/` | `GET` (dodatna radnja `@action`) |

Isto vrijedi za `authors` i `publishers`.

## Preglednik API-ja

DRF pri pristupu iz preglednika prikazuje HTML sučelje (engl. *browsable API*) s obrascima za slanje zahtjeva. Programi koji šalju zaglavlje `Accept: application/json` dobivaju čisti JSON. Isto možete vidjeti dodavanjem `?format=json` na adresu.

{: .zadatak-title }
> Zadatak 11.2 · Skupovi pogleda i dodatne radnje
>
> 1. Napravite `api/views.py` i `api/urls.py` iz primjera i posjetite `http://127.0.0.1:8000/api/`. Otvorite `books`, isprobajte pretragu `?search=` i poredak `?ordering=-publication_date`, otvorite detalje jedne knjige i pogledajte isti odgovor s `?format=json`.
> 2. Dodajte na `PublisherViewSet` radnju koja vraća sve knjige izdavača (`/api/publishers/<pk>/books/`).
> 3. Dodajte na `BookViewSet` radnju `recent` koja vraća pet najnovijih knjiga (`/api/books/recent/`). Radnja se ne odnosi na jednu knjigu, pa koristite `detail=False`.
> 4. Napišite `AuthorDetailSerializer` koji uz podatke o autoru sadrži i ugniježđeni popis njegovih knjiga (`books = BookSerializer(many=True, read_only=True)`). Koristite ga samo za detalje autora tako da u `AuthorViewSet` nadjačate metodu `get_serializer_class()`. Naziv trenutne radnje nalazi se u `self.action` (`"list"`, `"retrieve"`, `"create"`...).

<details class="rjesenje" markdown="block">
<summary>Rješenje zadatka 11.2</summary>

`api/serializers.py`
{: .datoteka }

``` python
class AuthorDetailSerializer(AuthorSerializer):
    books = BookSerializer(many=True, read_only=True)

    class Meta(AuthorSerializer.Meta):
        fields = AuthorSerializer.Meta.fields + ["books"]
```

`api/views.py`
{: .datoteka }

``` python
from .serializers import AuthorDetailSerializer, AuthorSerializer, BookSerializer, PublisherSerializer


class PublisherViewSet(viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer

    @action(detail=True)
    def books(self, request, pk=None):
        publisher = self.get_object()
        books = publisher.books.select_related("author", "publisher")
        return Response(BookSerializer(books, many=True).data)


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return AuthorDetailSerializer
        return super().get_serializer_class()

    # ... radnja books ...


class BookViewSet(viewsets.ModelViewSet):
    # ...

    @action(detail=False)
    def recent(self, request):
        books = self.get_queryset().order_by("-publication_date")[:5]
        return Response(self.get_serializer(books, many=True).data)
```

Usmjerivač sam dodaje adrese `/api/publishers/<pk>/books/` i `/api/books/recent/`, a nove radnje vide se i u pregledniku API-ja pod gumbom *Extra Actions*. Za popis autora i dalje se koristi kraći `AuthorSerializer`, pa popis ne učitava knjige svih autora.

</details>

## Ovlasti i autentifikacija

Trenutno svatko može brisati knjige. U `settings.py` postavljamo zadana pravila za cijeli API:

``` python
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
}
```

`IsAuthenticatedOrReadOnly` svima dopušta čitanje (`GET`, `HEAD`, `OPTIONS`), a izmjene samo prijavljenim korisnicima. Ostale ugrađene klase su `AllowAny`, `IsAuthenticated`, `IsAdminUser` i `DjangoModelPermissions` (koristi ovlasti iz [poglavlja 12](12-autentifikacija-autorizacija.md)).

Ovlasti se mogu zadati i za pojedini pogled, a možemo napisati i vlastite:

``` python
from rest_framework import permissions


class IsStaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_staff


class PublisherViewSet(viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer
    permission_classes = [IsStaffOrReadOnly]
```

Ako ovlasti ovise o radnji, pogled može nadjačati metodu `get_permissions()`:

``` python
from rest_framework.permissions import IsAdminUser


class BookViewSet(viewsets.ModelViewSet):
    # ...

    def get_permissions(self):
        if self.action == "destroy":
            return [IsAdminUser()]
        return super().get_permissions()
```

{: .zadatak-title }
> Zadatak 11.3 · Ovlasti
>
> 1. Dodajte postavke `REST_FRAMEWORK` u `settings.py`. Odjavite se i u pregledniku API-ja provjerite da i dalje možete čitati knjige, ali ne i stvarati ih.
> 2. Premjestite `IsStaffOrReadOnly` u datoteku `api/permissions.py` i primijenite je na izdavače i autore. Knjige neka i dalje smiju mijenjati svi prijavljeni korisnici, ali brisati samo korisnici s `is_staff`.
> 3. U administratorskom sučelju stvorite korisnika koji nije `is_staff`, prijavite se njime na `/api-auth/login/` i provjerite: smije li stvoriti knjigu, autora, smije li obrisati knjigu?

<details class="rjesenje" markdown="block">
<summary>Rješenje zadatka 11.3</summary>

`api/permissions.py`
{: .datoteka }

``` python
from rest_framework import permissions


class IsStaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_staff
```

`api/views.py`
{: .datoteka }

``` python
from rest_framework.permissions import IsAdminUser

from .permissions import IsStaffOrReadOnly


class PublisherViewSet(viewsets.ModelViewSet):
    # ...
    permission_classes = [IsStaffOrReadOnly]


class AuthorViewSet(viewsets.ModelViewSet):
    # ...
    permission_classes = [IsStaffOrReadOnly]


class BookViewSet(viewsets.ModelViewSet):
    # ...

    def get_permissions(self):
        if self.action == "destroy":
            return [IsAdminUser()]
        return super().get_permissions()
```

`BookViewSet` nema vlastiti `permission_classes`, pa koristi zadanu `IsAuthenticatedOrReadOnly` iz postavki. Obični korisnik može stvoriti knjigu, ali pri stvaranju autora i brisanju knjige dobiva `403 Forbidden`. Klasa `IsAdminUser` unatoč imenu provjerava `is_staff`, a ne `is_superuser`.

</details>

### Autentifikacija tokenom

`SessionAuthentication` koristi kolačić sesije, što radi u pregledniku nakon prijave na `/api-auth/login/`. Ostali klijenti (mobilne aplikacije, skripte) uz svaki zahtjev šalju **token**. Dodajemo aplikaciju i adresu za dobivanje tokena:

``` python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "rest_framework.authtoken",
]
```

``` shell
$ python manage.py migrate
```

``` python
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    # ...
    path("api/token/", obtain_auth_token),
]
```

## Isprobavanje API-ja iz terminala

``` shell
$ curl http://127.0.0.1:8000/api/books/
$ curl "http://127.0.0.1:8000/api/books/?search=rat&ordering=title"

$ curl -X POST http://127.0.0.1:8000/api/token/ -d "username=admin&password=lozinka"
{"token":"9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"}

$ curl -X POST http://127.0.0.1:8000/api/books/ \
    -H "Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b" \
    -H "Content-Type: application/json" \
    -d '{"title": "Nova knjiga", "author": 1, "publication_date": "2024-05-01"}'

$ curl -X DELETE http://127.0.0.1:8000/api/books/5/ \
    -H "Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
```

{: .napomena }
> U Windows PowerShellu `curl` može biti zamjenski naziv za `Invoke-WebRequest`. Koristite `curl.exe` ili alate s grafičkim sučeljem poput Postmana ili Bruna, a za jednostavne provjere dovoljan je i preglednik API-ja.

{: .zadatak-title }
> Zadatak 11.4 · API iz terminala
>
> 1. Dodajte `rest_framework.authtoken` i adresu `api/token/`, pokrenite migracije i dohvatite popis knjiga naredbom `curl`. Koliko knjiga vraća jedan odgovor i gdje je adresa sljedeće stranice?
> 2. Bez tokena pokušajte stvoriti knjigu metodom `POST`. Koji statusni kod dobivate?
> 3. Dobijte token za svog administratora i stvorite novu knjigu.
> 4. Pošaljite knjigu s datumom izdanja u budućnosti i pročitajte odgovor.
> 5. Izmijenite samo naslov knjige metodom `PATCH`.

<details class="rjesenje" markdown="block">
<summary>Rješenje zadatka 11.4</summary>

Zbog postavke `PAGE_SIZE` odgovor sadrži najviše 10 knjiga, a popis je omotan u rječnik s ključevima `count`, `next`, `previous` i `results`:

``` shell
$ curl http://127.0.0.1:8000/api/books/
{"count":42,"next":"http://127.0.0.1:8000/api/books/?page=2","previous":null,"results":[...]}
```

Bez tokena:

``` shell
$ curl -i -X POST http://127.0.0.1:8000/api/books/ \
    -H "Content-Type: application/json" \
    -d '{"title": "Nova knjiga", "author": 1, "publication_date": "2024-05-01"}'
HTTP/1.1 403 Forbidden
{"detail":"Authentication credentials were not provided."}
```

Dobivamo `403`, a ne `401`, jer je prva klasa u `DEFAULT_AUTHENTICATION_CLASSES` `SessionAuthentication`, koja ne šalje zaglavlje `WWW-Authenticate`. Kada bi `TokenAuthentication` bila prva, odgovor bi bio `401 Unauthorized`.

Datum u budućnosti (uz token):

``` shell
$ curl -X POST http://127.0.0.1:8000/api/books/ \
    -H "Authorization: Token <token>" \
    -H "Content-Type: application/json" \
    -d '{"title": "Iz budućnosti", "author": 1, "publication_date": "2100-01-01"}'
{"publication_date":["Datum izdanja ne može biti u budućnosti."]}
```

Djelomična izmjena:

``` shell
$ curl -X PATCH http://127.0.0.1:8000/api/books/5/ \
    -H "Authorization: Token <token>" \
    -H "Content-Type: application/json" \
    -d '{"title": "Novi naslov"}'
```

Metoda `PUT` s istim tijelom vratila bi `400` jer očekuje sva obavezna polja (`author`, `publication_date`).

</details>

## Dokumentacija i ostale teme

- **Dokumentacija API-ja**: paket [drf-spectacular](https://drf-spectacular.readthedocs.io/) iz pogleda i serializatora generira OpenAPI shemu i interaktivno sučelje Swagger UI.
- **CORS**: ako se API poziva iz JavaScripta s druge domene (npr. React aplikacija na `localhost:5173`), preglednik to blokira dok poslužitelj izričito ne dopusti. Za to se koristi paket `django-cors-headers`.
- **Filtriranje po poljima**: paket `django-filter` omogućuje upite poput `/api/books/?author=3&publisher=2`.
- **Verzioniranje**: kada se API mijenja na nekompatibilan način, uvodi se nova verzija, npr. `/api/v2/`.
