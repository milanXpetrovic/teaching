---
author: Milan Petrović
title: "10. Upravljanje statičkim datotekama i multimedijom"
layout: default
parent: PZW
nav_order: 10
has_children: false
has_toc: false
nav_exclude: false
---

# Upravljanje statičkim datotekama i multimedijom
{: .no_toc }


## Statičke i medijske datoteke

Django razlikuje dvije vrste datoteka koje nisu Python kod ni predlošci:

| | Statičke datoteke (*static*) | Medijske datoteke (*media*) |
| --- | --- | --- |
| što su | CSS, JavaScript, slike sučelja, fontovi | datoteke koje učitavaju korisnici: fotografije, PDF-ovi |
| tko ih stvara | programer, dio su koda | korisnici, za vrijeme rada aplikacije |
| idu u Git | da | ne |
| postavke | `STATIC_URL`, `STATICFILES_DIRS`, `STATIC_ROOT` | `MEDIA_URL`, `MEDIA_ROOT` |
| u predlošku | `static` oznaka | atribut `.url` polja |

Nastavljamo s projektom `knjiznica` iz [poglavlja 7](07-genericki-pogledi.md): projektu ćemo dodati vlastiti CSS i logo, autorima fotografije, a knjigama naslovnice.

{: .napomena }
> Ako vaš projekt nije potpun, preuzmite [projekt `knjiznica` sa svim što je napravljeno u poglavljima 7–9](https://github.com/milanXpetrovic/teaching/tree/main/_projekti/knjiznica-pocetak-10) i pokrenite ga prema uputama u datoteci `README.md`.

## Vanjski CSS

Najjednostavniji način dodavanja stila je uvoz gotovog CSS-a s vanjskog poslužitelja (CDN-a), npr. Bootstrapa, u zaglavlje osnovnog predloška:

{% raw %}
``` django
<head>
    <meta charset="utf-8">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
    <title>{% block title %}Knjižnica{% endblock %}</title>
</head>
```
{% endraw %}

Prednost je jednostavnost, a nedostatak ovisnost o tuđem poslužitelju (i o internetskoj vezi za vrijeme razvoja). Za vlastiti CSS koristimo statičke datoteke.

## Statičke datoteke

### Postavke

Aplikacija `django.contrib.staticfiles` je već u `INSTALLED_APPS`, a u `settings.py` postoji:

``` python
STATIC_URL = "static/"
```

`STATIC_URL` je URL prefiks pod kojim su statičke datoteke dostupne, npr. `/static/main/style.css`.

### Direktorij za statičke datoteke

Kao i kod predložaka, statičke datoteke aplikacije spremamo u direktorij `static/` unutar aplikacije, s dodatnim poddirektorijem imena aplikacije kao imenskim prostorom:

``` text
main/
└── static/
    └── main/
        ├── style.css
        └── img/
            └── logo.png
```

Sadržaj datoteke `style.css` možete proizvoljno zadati. Primjerice:

`main/static/main/style.css`
{: .datoteka }

``` css
h1 {
    color: blue;
    text-align: center;
}

h2 {
    text-align: center;
}

#sidebar li {
    list-style-type: none;
    display: inline-block;
}

#sidebar li a {
    padding: 16px;
}
```

### Korištenje u predlošku

{% raw %}
Statičku datoteku u predlošku referenciramo oznakom `static`, koju prvo moramo učitati s `{% load static %}`. CSS uključujemo u osnovni predložak, pa vrijedi za sve stranice:

`templates/base_generic.html`
{: .datoteka }

``` django
{% load static %}
<!DOCTYPE html>
<html lang="hr">
<head>
    <meta charset="utf-8">
    <link rel="stylesheet" href="{% static 'main/style.css' %}">
    <title>{% block title %}Knjižnica{% endblock %}</title>
</head>
```

Oznaka `{% static 'main/style.css' %}` postaje `/static/main/style.css`. Adresu ne pišemo ručno jer se `STATIC_URL` u produkciji često mijenja (npr. u adresu CDN-a).
{% endraw %}

{: .upozorenje }
> Oznaku `load static` treba navesti u **svakom** predlošku koji koristi `static`, i u podređenim predlošcima, jer se učitane oznake ne nasljeđuju.

Na isti način dodajemo slike i JavaScript:

{% raw %}
``` django
<img src="{% static 'main/img/logo.png' %}" alt="Logo knjižnice">
<script src="{% static 'main/app.js' %}" defer></script>
```
{% endraw %}

{: .napomena }
> Ako se promjena CSS-a ne vidi, preglednik vjerojatno koristi spremljenu (*cache*) verziju. Osvježite stranicu s <kbd>Ctrl</kbd>+<kbd>F5</kbd> (na macOS-u <kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>R</kbd>). Ako ste direktorij `static` stvorili dok je poslužitelj radio, ponovno ga pokrenite.

{: .zadatak-title }
> Zadatak 10.1 · Vlastiti CSS
>
> 1. Unutar aplikacije `main` stvorite direktorij `static/main` i u njemu datoteku `style.css` iz primjera. Uključite je u `base_generic.html` i provjerite da je izbornik (`#sidebar`) sada vodoravan.
> 2. Otvorite `http://127.0.0.1:8000/static/main/style.css` u pregledniku. Što se dogodi ako u predlošku izostavite `{% raw %}{% load static %}{% endraw %}`?
> 3. Dopunite `style.css` tako da elementima s klasama `book` i `author` (iz predložaka `book_list.html` i `author_list.html`) dodate obrub.

<details class="rjesenje" markdown="block">
<summary>Rješenje zadatka 10.1</summary>

Bez oznake `load static` Django javlja grešku `TemplateSyntaxError: Invalid block tag ... 'static'`, jer oznaka `static` nije ugrađena, nego dolazi iz biblioteke oznaka koju treba učitati.

`main/static/main/style.css`
{: .datoteka }

``` css
.book {
    border-color: cyan;
    border-style: double;
    padding: 0 20px 20px;
    margin-bottom: 10px;
}

.author {
    border-color: olive;
    border-style: double;
    padding: 0 20px 20px;
    margin-bottom: 10px;
}
```

Klase `book` i `author` već postoje u predlošcima iz [poglavlja 7](07-genericki-pogledi.md), pa predloške ne treba mijenjati.

</details>

### Zajedničke statičke datoteke projekta

Datoteke koje ne pripadaju nijednoj aplikaciji (npr. zajednički logo) držimo u direktoriju `static/` u korijenu projekta i navodimo ga u postavkama:

`knjiznica/settings.py`
{: .datoteka }

``` python
STATICFILES_DIRS = [BASE_DIR / "static"]
```

Django za vrijeme razvoja traži datoteke u direktorijima iz `STATICFILES_DIRS` i u `static/` direktorijima aplikacija. Naredbom `python manage.py findstatic main/style.css` možete provjeriti gdje je datoteka pronađena.

### Statičke datoteke u produkciji

Razvojni poslužitelj poslužuje statičke datoteke samo dok je `DEBUG = True`. U produkciji se sve statičke datoteke skupljaju u jedan direktorij koji poslužuje web poslužitelj (npr. Nginx) ili paket WhiteNoise:

``` python
STATIC_ROOT = BASE_DIR / "staticfiles"
```

``` shell
$ python manage.py collectstatic
```

Naredba `collectstatic` kopira datoteke iz svih aplikacija i iz `STATICFILES_DIRS` u `STATIC_ROOT`. Direktorij `staticfiles/` ne ide u Git jer se uvijek može ponovno stvoriti.

Kako preglednici ne bi koristili staru verziju datoteke nakon promjene, koristi se pohrana koja imenu datoteke dodaje sažetak sadržaja (npr. `style.3f2a1c.css`):

``` python
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
}
```

{: .napomena }
> Jednostavan način posluživanja statičkih datoteka iz same Django aplikacije je paket [WhiteNoise](https://whitenoise.readthedocs.io/): nakon instalacije dodaje se `"whitenoise.middleware.WhiteNoiseMiddleware"` u `MIDDLEWARE`, odmah iza `SecurityMiddleware`.

{: .zadatak-title }
> Zadatak 10.2 · Zajedničke datoteke i `collectstatic`
>
> 1. U korijenu projekta stvorite direktorij `static/img/`, spremite u njega bilo koju sliku pod imenom `logo.png` i prikažite je u zaglavlju osnovnog predloška, ispred naslova "Moja knjižnica".
> 2. Naredbom `findstatic` provjerite gdje je Django pronašao `img/logo.png`, a gdje `main/style.css`.
> 3. Postavite `STATIC_ROOT`, pokrenite `collectstatic` i pregledajte sadržaj direktorija `staticfiles/`. Odakle su došle datoteke administratorskog sučelja?
> 4. Dodajte `staticfiles/` u `.gitignore`.

<details class="rjesenje" markdown="block">
<summary>Rješenje zadatka 10.2</summary>

``` text
knjiznica/
├── knjiznica/
├── main/
│   └── static/main/style.css
├── static/
│   └── img/logo.png
└── templates/
```

`knjiznica/settings.py`
{: .datoteka }

``` python
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
```

`templates/base_generic.html`
{: .datoteka }

{% raw %}
``` django
<body>
    <header>
        <img src="{% static 'img/logo.png' %}" alt="Logo knjižnice" height="60">
        <h1>Moja knjižnica</h1>
    </header>
```
{% endraw %}

``` shell
$ python manage.py findstatic img/logo.png
Found 'img/logo.png' here:
  .../knjiznica/static/img/logo.png
$ python manage.py findstatic main/style.css
Found 'main/style.css' here:
  .../knjiznica/main/static/main/style.css
$ python manage.py collectstatic
```

U `staticfiles/` se nalaze direktoriji `img/`, `main/` i `admin/`. Datoteke u `admin/` dolaze iz aplikacije `django.contrib.admin`, koja ima vlastiti direktorij `static/admin/` unutar instaliranog paketa Django. Zato `collectstatic` skuplja datoteke iz svih aplikacija u `INSTALLED_APPS`, a ne samo iz naših.

`.gitignore`
{: .datoteka }

``` text
staticfiles/
media/
```

</details>

## Medijske datoteke

### Postavke

`knjiznica/settings.py`
{: .datoteka }

``` python
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
```

`MEDIA_ROOT` je direktorij na disku gdje se spremaju učitane datoteke, a `MEDIA_URL` URL prefiks pod kojim su dostupne.

Za vrijeme razvoja medijske datoteke poslužuje Django. Dopunjujemo URL-ove projekta:

`knjiznica/urls.py`
{: .datoteka }

``` python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("main.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

Funkcija `static()` dodaje uzorke samo kada je `DEBUG = True`. U produkciji medijske datoteke poslužuje web poslužitelj ili vanjska pohrana (npr. S3, preko paketa `django-storages`).

### Polja `ImageField` i `FileField`

Za rad sa slikama potreban je paket Pillow:

``` shell
$ python -m pip install Pillow
```

Dodajmo autoru fotografiju.

`main/models.py`
{: .datoteka }

``` python
import uuid
from pathlib import Path

from django.db import models


def author_photo_path(instance, filename):
    """Sprema fotografiju pod nasumičnim imenom, zadržavajući nastavak."""
    ext = Path(filename).suffix.lower()
    return f"autori/{uuid.uuid4().hex}{ext}"


class Author(models.Model):
    # ... postojeća polja ...
    photo = models.ImageField("fotografija", upload_to=author_photo_path, blank=True)
```

Argument `upload_to` određuje poddirektorij unutar `MEDIA_ROOT`. Može biti niz znakova (npr. `"autori/"`) ili funkcija koja vraća putanju. Funkcija nam omogućuje da datoteke ne spremamo pod imenom koje je zadao korisnik, čime izbjegavamo sukobe imena i čudne znakove.

{: .napomena }
> Funkcija za `upload_to` mora biti definirana na razini modula (ne kao `lambda` ni kao metoda), jer se njezino ime zapisuje u migraciju.

U bazi se ne sprema sama datoteka, nego samo putanja do nje, npr. `autori/9f1c...e2.jpg`.

{: .zadatak-title }
> Zadatak 10.3 · Polja za slike
>
> 1. Postavite `MEDIA_URL` i `MEDIA_ROOT`, dopunite `knjiznica/urls.py`, instalirajte Pillow i dodajte autoru polje `photo`. Napravite i primijenite migraciju.
> 2. U administratorskom sučelju jednom autoru dodajte fotografiju. Pronađite datoteku u direktoriju `media/` i u ljusci ispišite `author.photo.name` i `author.photo.url`.
> 3. Dodajte knjizi polje `cover` (`ImageField`) za naslovnicu. Naslovnice spremajte u `knjige/naslovnice/` pod nasumičnim imenom, kao fotografije autora.
> 4. Pokušajte u administratorskom sučelju kao naslovnicu učitati datoteku koja nije slika (npr. `.txt` preimenovan u `.jpg`). Što se dogodi?

<details class="rjesenje" markdown="block">
<summary>Rješenje zadatka 10.3</summary>

``` python
>>> from main.models import Author
>>> a = Author.objects.exclude(photo="").first()
>>> a.photo.name
'autori/9f1c0b...e2.jpg'
>>> a.photo.url
'/media/autori/9f1c0b...e2.jpg'
```

Funkciju za putanju poopćimo tako da prima direktorij, a za svaki model napravimo kratku funkciju na razini modula:

`main/models.py`
{: .datoteka }

``` python
def random_name(directory, filename):
    ext = Path(filename).suffix.lower()
    return f"{directory}/{uuid.uuid4().hex}{ext}"


def author_photo_path(instance, filename):
    return random_name("autori", filename)


def book_cover_path(instance, filename):
    return random_name("knjige/naslovnice", filename)


class Book(models.Model):
    # ... postojeća polja ...
    cover = models.ImageField("naslovnica", upload_to=book_cover_path, blank=True)
```

``` shell
$ python manage.py makemigrations
$ python manage.py migrate
```

Ako datoteka nije ispravna slika, obrazac u administratorskom sučelju javlja grešku "Upload a valid image. The file you uploaded was either not an image or a corrupted image." Provjera ne gleda nastavak imena, nego Pillowom otvara sadržaj datoteke.

</details>

### Učitavanje datoteka kroz obrazac

{% raw %}
Da bi obrazac mogao slati datoteke, element `<form>` mora imati atribut `enctype="multipart/form-data"`, a metoda mora biti POST. Bez tog atributa preglednik šalje samo ime datoteke.

``` django
<form method="post" enctype="multipart/form-data">
    {% csrf_token %}
    {{ form }}
    <button type="submit">Spremi</button>
</form>
```
{% endraw %}

Učitane datoteke Django sprema u `request.FILES`, a ne u `request.POST`. Generički pogledi `CreateView` i `UpdateView` to obrađuju sami. U funkcijskom pogledu obrascu predajemo oba rječnika:

``` python
form = AuthorForm(request.POST, request.FILES, instance=author)
```

`ModelForm` za autora s fotografijom:

`main/forms.py`
{: .datoteka }

``` python
class AuthorForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = ["name", "address", "city", "country", "date_of_birth", "date_of_death", "photo"]

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if photo and photo.size > 2 * 1024 * 1024:
            raise forms.ValidationError("Fotografija smije imati najviše 2 MB.")
        return photo
```

`ImageField` uz pomoć Pillowa sam provjerava je li učitana datoteka stvarno slika. Za ostale datoteke dopuštene nastavke ograničavamo validatorom:

``` python
from django.core.validators import FileExtensionValidator

pdf = models.FileField(
    upload_to="knjige/pdf/",
    blank=True,
    validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
)
```

### Prikaz u predlošku

{% raw %}
Adresu datoteke daje atribut `.url` polja. Kako polje može biti prazno, prvo provjeravamo postoji li datoteka:

``` django
{% if author.photo %}
    <img src="{{ author.photo.url }}" alt="Fotografija: {{ author.name }}" width="200">
{% else %}
    <p>Fotografija nije dostupna.</p>
{% endif %}
```
{% endraw %}

Ostali korisni atributi su `author.photo.name` (putanja unutar `MEDIA_ROOT`), `author.photo.size` (veličina u bajtovima), te za slike `author.photo.width` i `author.photo.height`.

{: .upozorenje }
> Django pri brisanju objekta ili zamjeni datoteke **ne briše** staru datoteku s diska. Za čišćenje se koristi signal `post_delete` ili paket `django-cleanup`.

{: .zadatak-title }
> Zadatak 10.4 · Učitavanje i prikaz slika
>
> 1. Prikažite fotografiju na stranici s detaljima autora, a na popisu autora kao manju sličicu (širine 60 piksela). Autori bez fotografije neka na popisu nemaju sliku.
> 2. Napravite stranice za dodavanje (`autori/novi/`) i uređivanje autora (`autori/<int:pk>/uredi/`) generičkim pogledima i obrascem `AuthorForm`. Provjerite što se dogodi ako iz obrasca uklonite `enctype`.
> 3. Dodajte polje `cover` u `BookForm` iz [poglavlja 8](08-obrasci-get-post-modelforms.md) tako da se naslovnica može učitati i kroz postojeći obrazac za knjige. Prikažite naslovnice na popisu knjiga.

<details class="rjesenje" markdown="block">
<summary>Rješenje zadatka 10.4</summary>

`templates/main/author_detail.html`
{: .datoteka }

{% raw %}
``` django
<h2>{{ author.name }}</h2>
{% if author.photo %}
    <img src="{{ author.photo.url }}" alt="Fotografija: {{ author.name }}" width="200">
{% endif %}
```
{% endraw %}

`templates/main/author_list.html`
{: .datoteka }

{% raw %}
``` django
<div class="author">
    {% if author.photo %}
        <img src="{{ author.photo.url }}" alt="" width="60">
    {% endif %}
    <h4><a href="{{ author.get_absolute_url }}">{{ author.name }}</a></h4>
```
{% endraw %}

`main/views.py`
{: .datoteka }

``` python
from .forms import AuthorForm, BookForm


class AuthorCreate(SuccessMessageMixin, CreateView):
    model = Author
    form_class = AuthorForm
    success_message = "Autor „%(name)s” je dodan."


class AuthorUpdate(SuccessMessageMixin, UpdateView):
    model = Author
    form_class = AuthorForm
    success_message = "Autor „%(name)s” je izmijenjen."
```

`main/urls.py`
{: .datoteka }

``` python
path("autori/novi/", views.AuthorCreate.as_view(), name="author_create"),
path("autori/<int:pk>/uredi/", views.AuthorUpdate.as_view(), name="author_update"),
```

`templates/main/author_form.html`
{: .datoteka }

{% raw %}
``` django
{% extends "base_generic.html" %}

{% block content %}
<h2>{% if object %}Uredi autora{% else %}Novi autor{% endif %}</h2>
<form method="post" enctype="multipart/form-data">
    {% csrf_token %}
    {{ form }}
    <button type="submit">Spremi</button>
</form>
{% endblock %}
```
{% endraw %}

Bez `enctype` preglednik ne šalje sadržaj datoteke, pa je `request.FILES` prazan. Polje `photo` nije obavezno, zato obrazac prolazi provjeru i autor se spremi, ali bez fotografije. Greška se ne prikazuje, pa je lako previdjeti.

Za knjige u `BookForm` dodajemo `"cover"` u `fields`, a u `templates/main/book_form.html` atribut `enctype="multipart/form-data"`. Na popisu knjiga:

{% raw %}
``` django
<div class="book">
    {% if book.cover %}
        <img src="{{ book.cover.url }}" alt="Naslovnica: {{ book.title }}" width="80">
    {% endif %}
    <h4>{{ book.title }}</h4>
```
{% endraw %}

</details>

### Sigurnost učitanih datoteka
{: #sigurnost-ucitanih-datoteka }

Datoteke koje šalju korisnici treba smatrati nepouzdanima:

- ograničite dopuštene vrste i veličinu datoteka,
- ne koristite ime datoteke koje je poslao korisnik (zato `upload_to` funkcija),
- ne dopuštajte učitavanje HTML-a ni SVG-a koji bi se prikazivali na vašoj domeni (mogu sadržavati JavaScript),
- direktorij `media/` ne stavljajte u Git i u produkciji ga poslužujte tako da se datoteke nikad ne izvršavaju kao kod.

Više o tome u [poglavlju 13](13-sigurnost.md).
