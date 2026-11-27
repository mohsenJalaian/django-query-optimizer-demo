
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from library.models import Author, Book, Publisher, Review


class Command(BaseCommand):
    help = "Create sample data for ORM optimization experiments."

    @transaction.atomic
    def handle(self, *args, **options):
        Review.objects.all().delete()
        Book.objects.all().delete()
        Author.objects.all().delete()
        Publisher.objects.all().delete()

        publishers = [
            Publisher(name=f"Publisher {i}", city=f"City {i}")
            for i in range(1, 6)
        ]
        Publisher.objects.bulk_create(publishers)

        publishers = list(Publisher.objects.all())

        authors = [
            Author(
                name=f"Author {i}",
                email=f"author{i}@example.com",
                bio=f"Biography of author {i}",
            )
            for i in range(1, 21)
        ]
        Author.objects.bulk_create(authors)

        authors = list(Author.objects.all())

        books = []
        for i in range(1, 101):
            books.append(
                Book(
                    title=f"Book {i}",
                    description=f"Description of book {i}",
                    price=Decimal("10.00") + Decimal(i),
                    publisher=publishers[(i - 1) % len(publishers)],
                    published_at=date.today() - timedelta(days=i * 10),
                )
            )

        Book.objects.bulk_create(books)

        books = list(Book.objects.all())

        for index, book in enumerate(books):
            book.authors.add(
                authors[index % len(authors)],
                authors[(index + 1) % len(authors)],
            )

        reviews = [
            Review(
                book=book,
                reviewer_name=f"Reviewer {i}",
                rating=(i % 5) + 1,
                comment=f"Review {i} for {book.title}",
            )
            for i, book in enumerate(books, start=1)
            for _ in range(5)
        ]

        Review.objects.bulk_create(reviews)

        self.stdout.write(
            self.style.SUCCESS(
                "Sample data created successfully: "
                "5 publishers, 20 authors, 100 books, 500 reviews."
            )
        )
