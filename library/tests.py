from django.test import TestCase


from library.services.query_examples import (
    get_books_with_authors_optimized,
    get_books_with_publishers_optimized,
    get_books_with_review_counts,
    get_review_statistics,
)
from library.models import Author, Book, Publisher, Review

class QueryOptimizationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        publisher = Publisher.objects.create(
            name="Test Publisher",
            city="Test City",
        )

        for i in range(10):
            Book.objects.create(
                title=f"Test Book {i}",
                description="Test description",
                price=10,
                publisher=publisher,
                published_at="2026-01-01",
            )
        Review.objects.bulk_create([
            Review(
                book=book,
                reviewer_name=f"Reviewer {i}",
                rating=5,
            )
            for i, book in enumerate(Book.objects.all(), start=1)
        ])

    def test_select_related_uses_one_query(self):
        with self.assertNumQueries(1):
            result = get_books_with_publishers_optimized()

        self.assertEqual(len(result), 10)
        self.assertEqual(
            result[0]["publisher"],
            "Test Publisher",
        )

    def test_prefetch_related_uses_two_queries(self):
        with self.assertNumQueries(2):
            result = get_books_with_authors_optimized()

        self.assertEqual(len(result), 10)
        self.assertEqual(len(result[0]["authors"]), 0)
    def test_annotate_review_counts(self):
        with self.assertNumQueries(1):
            result = get_books_with_review_counts()

        self.assertEqual(len(result), 10)
        self.assertEqual(result[0]["review_count"], 1)
    def test_aggregate_review_statistics(self):
        with self.assertNumQueries(1):
            result = get_review_statistics()

        self.assertEqual(result["average_rating"], 5.0)
        self.assertEqual(result["total_reviews"], 10)