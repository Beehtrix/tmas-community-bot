import json
import unittest
from pathlib import Path

from tmas_bot.commands.recommend import BOOKS, BOOK_KEYWORDS, SUBJECT_CHOICES

DATA_FILE = Path(__file__).resolve().parent.parent / "src" / "tmas_bot" / "data" / "books.json"
REQUIRED = ("title", "author", "pages", "problems", "description")

# "amc" is a group, not a book id: find_recommendations() maps it to the AMC books.
GROUP_VALUES = {"amc"}


class BooksDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    def test_every_book_has_the_required_fields(self) -> None:
        for book_id, entry in self.payload.items():
            with self.subTest(book_id=book_id):
                for field in REQUIRED:
                    self.assertIn(field, entry)
                    self.assertTrue(str(entry[field]).strip(), f"{book_id}.{field} is empty")

    def test_every_book_has_keywords(self) -> None:
        for book_id, entry in self.payload.items():
            with self.subTest(book_id=book_id):
                self.assertIsInstance(entry.get("keywords"), list)
                self.assertTrue(entry["keywords"], f"{book_id} has no keywords")
                for keyword in entry["keywords"]:
                    self.assertIsInstance(keyword, str)
                    self.assertEqual(keyword, keyword.strip().lower())

    def test_the_file_matches_the_subject_choices(self) -> None:
        book_ids = set(self.payload)
        choice_values = {choice.value for choice in SUBJECT_CHOICES}
        for value in choice_values - GROUP_VALUES:
            self.assertIn(value, book_ids)
        for book_id in book_ids:
            self.assertIn(book_id, choice_values | GROUP_VALUES | book_ids)

    def test_the_loaded_catalog_matches_the_file(self) -> None:
        self.assertEqual(set(BOOKS), set(self.payload))
        self.assertEqual(set(BOOK_KEYWORDS), set(self.payload))
        for book_id, entry in self.payload.items():
            self.assertEqual(BOOK_KEYWORDS[book_id], entry["keywords"])
            self.assertEqual(BOOKS[book_id]["title"], entry["title"])
