import unittest

from tmas_bot.commands.books import BOOK_GROUPS, books_by_group
from tmas_bot.commands.recommend import BOOKS


class BooksCommandTests(unittest.TestCase):
    def test_every_book_is_in_exactly_one_group(self) -> None:
        listed = [book_id for ids in BOOK_GROUPS.values() for book_id in ids]
        self.assertEqual(len(listed), len(set(listed)))
        self.assertEqual(set(listed), set(BOOKS))

    def test_the_groups_are_the_four_subject_areas(self) -> None:
        self.assertEqual(
            list(BOOK_GROUPS),
            ["Competition Math", "AP Math & CS", "AP Sciences", "Social Sciences"],
        )

    def test_a_group_renders_one_line_per_book_with_its_title(self) -> None:
        lines = books_by_group("AP Sciences")
        self.assertEqual(len(lines), len(BOOK_GROUPS["AP Sciences"]))
        for line in lines:
            self.assertIn("—", line)
            for book_id in BOOK_GROUPS["AP Sciences"]:
                if BOOKS[book_id]["title"] in line:
                    break
            else:
                self.fail(f"line without a book title: {line}")

    def test_an_unknown_group_is_empty(self) -> None:
        self.assertEqual(books_by_group("No Such Area"), [])
