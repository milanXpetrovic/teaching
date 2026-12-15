from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import BookForm, ContactForm
from .models import Author, Book, Publisher


def homepage(request):
    context = {
        "num_books": Book.objects.count(),
        "num_authors": Author.objects.count(),
        "num_publishers": Publisher.objects.count(),
        "top_publishers": Publisher.objects.annotate(num_books=Count("books"))
        .order_by("-num_books", "name")[:3],
    }
    return render(request, "main/homepage.html", context)


# Izdavači (poglavlje 7)

class PublisherList(ListView):
    model = Publisher


class CroatianPublisherList(ListView):
    queryset = Publisher.objects.filter(country="Hrvatska")


class PublisherBookList(ListView):
    template_name = "main/books_by_publisher.html"

    def get_queryset(self):
        self.publisher = get_object_or_404(Publisher, name=self.kwargs["publisher"])
        return Book.objects.filter(publisher=self.publisher)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["publisher"] = self.publisher
        return context


# Knjige (poglavlja 7 i 8)

class BookList(ListView):
    model = Book
    paginate_by = 5

    def get_queryset(self):
        queryset = Book.objects.select_related("author", "publisher")
        q = self.request.GET.get("q", "").strip()
        if q:
            queryset = queryset.filter(Q(title__icontains=q) | Q(author__name__icontains=q))
        return queryset


class BookDetail(DetailView):
    model = Book


class RecentBookList(ListView):
    template_name = "main/book_list.html"

    def get_queryset(self):
        return Book.objects.select_related("author").order_by("-publication_date")[:5]


class YearBookList(ListView):
    template_name = "main/book_list.html"
    allow_empty = False

    def get_queryset(self):
        return Book.objects.filter(
            publication_date__year=self.kwargs["godina"]
        ).select_related("author")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["godina"] = self.kwargs["godina"]
        return context


class BookCreate(SuccessMessageMixin, CreateView):
    model = Book
    form_class = BookForm
    success_message = "Knjiga „%(title)s” je dodana."


class BookUpdate(SuccessMessageMixin, UpdateView):
    model = Book
    form_class = BookForm
    success_message = "Knjiga „%(title)s” je izmijenjena."


class BookDelete(SuccessMessageMixin, DeleteView):
    model = Book
    success_url = reverse_lazy("main:book_list")
    success_message = "Knjiga je obrisana."


# Autori (poglavlje 7)

class AuthorList(ListView):
    model = Author
    paginate_by = 3


class AuthorDetail(DetailView):
    model = Author


class AuthorBookList(ListView):
    template_name = "main/book_list.html"

    def get_queryset(self):
        self.author = get_object_or_404(Author, pk=self.kwargs["pk"])
        return Book.objects.filter(author=self.author).select_related("author")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["author"] = self.author
        return context


# Kontakt (poglavlje 8)

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            # ovdje bi se npr. poslala e-pošta
            messages.success(request, f"Hvala, {name}! Poruka je poslana.")
            return redirect("main:contact")
    else:
        form = ContactForm()

    return render(request, "main/contact.html", {"form": form})
