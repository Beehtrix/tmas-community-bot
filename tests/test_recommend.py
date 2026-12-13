import unittest

from tmas_bot.commands.recommend import BOOKS, find_recommendations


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
