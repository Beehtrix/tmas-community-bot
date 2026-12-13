import unittest

from tmas_bot.commands.recommend import BOOKS, BOOK_KEYWORDS, find_recommendations, suggest_topics


class RecommendTests(unittest.TestCase):
    def test_singular_and_abbreviated_topics(self) -> None:
        expected = [
            ("derivative", BOOKS["ace-ap-calculus-ab"]["title"]),
            ("calc bc", BOOKS["ace-ap-calculus-bc"]["title"]),
            ("chem", BOOKS["ace-ap-chemistry"]["title"]),
            ("bio", BOOKS["ace-ap-biology"]["title"]),
            ("stats", BOOKS["ace-ap-statistics"]["title"]),
            (
                "matrix",
                BOOKS["ace-differential-equations-and-linear-algebra"]["title"],
            ),
            ("amc 10", BOOKS["amc-10-12-key"]["title"]),
            (
                "diff eq",
                BOOKS["ace-differential-equations-and-linear-algebra"]["title"],
            ),
        ]

        for topic, expected_title in expected:
            with self.subTest(topic=topic):
                results = find_recommendations(topic)
                titles = [book["title"] for book in results]
                self.assertIn(expected_title, titles)

        bc_results = find_recommendations("calc bc")
        self.assertEqual(bc_results[0]["title"], BOOKS["ace-ap-calculus-bc"]["title"])

    def test_subject_filter_narrows_results(self) -> None:
        amc_results = find_recommendations("amc 10", subject="amc")
        self.assertEqual(
            [book["title"] for book in amc_results],
            [
                BOOKS["amc-10-12-key"]["title"],
                BOOKS["ace-amc-10-12"]["title"],
            ],
        )

        physics_c_results = find_recommendations(
            "kinematics",
            subject="ace-ap-physics-c",
        )
        self.assertEqual(
            [book["title"] for book in physics_c_results],
            [BOOKS["ace-ap-physics-c"]["title"]],
        )

    def test_false_positive_prevention(self) -> None:
        binary_codes = find_recommendations("binary codes")
        self.assertEqual(
            [book["title"] for book in binary_codes],
            [BOOKS["ace-ap-csp"]["title"]],
        )

        self.assertEqual(find_recommendations("modes"), [])
        self.assertEqual(find_recommendations("biography"), [])

        chem_review = find_recommendations("chemistry review")
        self.assertEqual(
            [book["title"] for book in chem_review],
            [BOOKS["ace-ap-chemistry"]["title"]],
        )

    def test_unknown_and_blank_topics(self) -> None:
        self.assertEqual(find_recommendations("underwater basket weaving"), [])
        self.assertEqual(find_recommendations("   "), [])


if __name__ == "__main__":
    unittest.main()


class TopicAutocompleteTests(unittest.TestCase):
    def test_returns_keywords_that_match_the_typed_text(self) -> None:
        suggestions = suggest_topics("deriv")
        self.assertTrue(suggestions)
        for value in suggestions:
            self.assertIn("deriv", value)

    def test_empty_text_lists_every_keyword_once(self) -> None:
        suggestions = suggest_topics("")
        self.assertTrue(suggestions)
        self.assertEqual(len(suggestions), len(set(suggestions)))

    def test_caps_the_list_at_the_discord_choice_limit(self) -> None:
        self.assertLessEqual(len(suggest_topics("")), 25)
        self.assertLessEqual(len(suggest_topics("", limit=5)), 5)

    def test_selected_subject_narrows_the_keywords(self) -> None:
        everything = suggest_topics("")
        narrowed = suggest_topics("", subject="ace-ap-chemistry")
        self.assertTrue(narrowed)
        self.assertLess(len(narrowed), len(everything))
        allowed = set(BOOK_KEYWORDS["ace-ap-chemistry"])
        for value in narrowed:
            self.assertIn(value, allowed)

    def test_unknown_subject_returns_nothing(self) -> None:
        self.assertEqual(suggest_topics("", subject="no-such-book"), [])
