
from django.db import connection
from django.test.utils import CaptureQueriesContext

from library.models import Book, Review
from django.db.models import Avg, Count

def get_books_with_publishers_unoptimized():
    books = Book.objects.all()

    results = []

    for book in books:
        results.append({
            "title": book.title,
            "publisher": book.publisher.name,
        })

    return results


def measure_queries(func):
    with CaptureQueriesContext(connection) as queries:
        result = func()

    return {
        "result": result,
        "query_count": len(queries),
        "queries": [
            query["sql"] for query in queries.captured_queries
        ],
    }

def get_books_with_publishers_optimized():
    books = Book.objects.select_related("publisher")

    results = []

    for book in books:
        results.append({
            "title": book.title,
            "publisher": book.publisher.name,
        })

    return results

def get_books_with_authors_unoptimized():
    books = Book.objects.all()

    results = []

    for book in books:
        results.append({
            "title": book.title,
            "authors": [
                author.name for author in book.authors.all()
            ],
        })

    return results


def get_books_with_authors_optimized():
    books = Book.objects.prefetch_related("authors")

    results = []

    for book in books:
        results.append({
            "title": book.title,
            "authors": [
                author.name for author in book.authors.all()
            ],
        })

    return results


def get_books_with_related_data_optimized():
    books = (
        Book.objects
        .select_related("publisher")
        .prefetch_related("authors")
    )

    results = []

    for book in books:
        results.append({
            "title": book.title,
            "publisher": book.publisher.name,
            "authors": [
                author.name for author in book.authors.all()
            ],
        })

    return results

def get_books_with_reviews_unoptimized():
    books = Book.objects.all()

    results = []

    for book in books:
        results.append({
            "title": book.title,
            "reviews": [
                {
                    "reviewer": review.reviewer_name,
                    "rating": review.rating,
                }
                for review in book.reviews.all()
            ],
        })

    return results


def get_books_with_reviews_optimized():
    books = Book.objects.prefetch_related("reviews")

    results = []

    for book in books:
        results.append({
            "title": book.title,
            "reviews": [
                {
                    "reviewer": review.reviewer_name,
                    "rating": review.rating,
                }
                for review in book.reviews.all()
            ],
        })

    return results




def get_books_with_review_counts():
    return list(
        Book.objects
        .annotate(review_count=Count("reviews"))
        .values("title", "review_count")
    )

def get_review_statistics():
    return Review.objects.aggregate(
        average_rating=Avg("rating"),
        total_reviews=Count("id"),
    )
def get_high_rated_review_statistics():
    return Review.objects.filter(
        rating__gte=4
    ).aggregate(
        average_rating=Avg("rating"),
        total_reviews=Count("id"),
    )
def get_books_with_minimum_reviews(minimum=5):
    return list(
        Book.objects
        .annotate(review_count=Count("reviews"))
        .filter(review_count__gte=minimum)
        .values("title", "review_count")
    )