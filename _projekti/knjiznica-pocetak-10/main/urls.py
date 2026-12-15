from django.urls import path
from django.views.generic import TemplateView

from . import views

app_name = "main"

urlpatterns = [
    path("", views.homepage, name="homepage"),
    path("o-nama/", TemplateView.as_view(template_name="main/about.html"), name="about"),
    path("kontakt/", views.contact, name="contact"),

    path("izdavaci/", views.PublisherList.as_view(), name="publisher_list"),
    path("izdavaci/hrvatski/", views.CroatianPublisherList.as_view(), name="croatian_publishers"),
    path("izdavaci/<str:publisher>/", views.PublisherBookList.as_view(), name="publisher_books"),

    path("knjige/", views.BookList.as_view(), name="book_list"),
    path("knjige/nova/", views.BookCreate.as_view(), name="book_create"),
    path("knjige/nove/", views.RecentBookList.as_view(), name="recent_books"),
    path("knjige/godina/<int:godina>/", views.YearBookList.as_view(), name="books_by_year"),
    path("knjige/<int:pk>/", views.BookDetail.as_view(), name="book_detail"),
    path("knjige/<int:pk>/uredi/", views.BookUpdate.as_view(), name="book_update"),
    path("knjige/<int:pk>/obrisi/", views.BookDelete.as_view(), name="book_delete"),

    path("autori/", views.AuthorList.as_view(), name="author_list"),
    path("autori/<int:pk>/", views.AuthorDetail.as_view(), name="author_detail"),
    path("autori/<int:pk>/knjige/", views.AuthorBookList.as_view(), name="author_books"),
]
