from django import forms
from django.utils import timezone

from .models import Book


class ContactForm(forms.Form):
    name = forms.CharField(label="Ime", max_length=100)
    email = forms.EmailField(label="E-mail")
    subject = forms.CharField(label="Naslov", max_length=150)
    message = forms.CharField(label="Poruka", widget=forms.Textarea)
    cc_myself = forms.BooleanField(label="Pošalji kopiju meni", required=False)

    def clean_message(self):
        message = self.cleaned_data["message"]
        if len(message.split()) < 5:
            raise forms.ValidationError("Poruka mora imati barem 5 riječi.")
        return message

    def clean(self):
        cleaned_data = super().clean()
        subject = cleaned_data.get("subject", "")
        message = cleaned_data.get("message", "")
        if subject and subject.lower() in message.lower():
            raise forms.ValidationError("Poruka ne smije samo ponavljati naslov.")
        return cleaned_data


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "abstract", "author", "publisher", "publication_date"]
        labels = {
            "title": "Naslov",
            "abstract": "Sažetak",
            "author": "Autor",
            "publisher": "Izdavač",
            "publication_date": "Datum izdanja",
        }
        widgets = {
            "publication_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def clean_publication_date(self):
        date = self.cleaned_data["publication_date"]
        if date > timezone.localdate():
            raise forms.ValidationError("Datum izdanja ne može biti u budućnosti.")
        return date
