# Knjižnica: početno stanje za poglavlje 10

Projekt `knjiznica` sa svim što je napravljeno u poglavljima 7, 8 i 9 kolegija Programiranje za web. Služi kao polazište za [poglavlje 10](../../content/pzw/pw-sadrzaj/10-static-i-multimedija.md) ako vaš projekt nije potpun.

## Pokretanje

Linux i macOS:

``` shell
$ python -m venv .venv
$ source .venv/bin/activate
$ python -m pip install -r requirements.txt
$ python manage.py migrate
$ python manage.py loaddata knjiznica
$ python manage.py createsuperuser
$ python manage.py runserver
```

Windows (PowerShell): umjesto `source .venv/bin/activate` pokrenite `.venv\Scripts\Activate.ps1`.

Naredba `loaddata knjiznica` učitava 3 izdavača, 4 autora i 9 knjiga iz zadatka 7.2. Umjesto toga možete generirati nasumične podatke:

``` shell
$ python manage.py setup_test_data
```

## Što projekt sadrži

| Poglavlje | Sadržaj |
| --------- | ------- |
| 7 | modeli `Publisher`, `Author`, `Book`; popisi i detalji (generički pogledi), straničenje (`_paginacija.html`), knjige izdavača, autora i godine, najnovije knjige, hrvatski izdavači, pretraga, stranica "O nama", fixture `knjiznica.json` |
| 8 | pretraga po naslovu i autoru, kontaktni obrazac s porukama, `BookForm` i stvaranje, uređivanje i brisanje knjiga |
| 9 | tvornice (`main/factories.py`), naredbe `setup_test_data` (s `--publishers` i `--keep`) i `revert_seed` |

Ne sadrži rješenja "Zadataka za vježbu" s kraja poglavlja 8 i 9 (npr. `AuthorForm`) ni podatkovnu migraciju iz zadatka 9.5, kako bi poglavlje 10 počinjalo s jednom migracijom (`0001_initial`).

Baza (`db.sqlite3`) nije dio projekta, a ni `media/` ni `staticfiles/`: stvaraju se lokalno.
