import unittest

from tmas_bot.commands.volunteer import GITHUB_ORG_URL, VOLUNTEER_TRACKS


class VolunteerTests(unittest.TestCase):
    def test_three_tracks_with_a_link_each(self) -> None:
        self.assertEqual(len(VOLUNTEER_TRACKS), 3)
        for name, description, where in VOLUNTEER_TRACKS:
            self.assertTrue(name.strip())
            self.assertTrue(description.strip())
            self.assertTrue(where.strip())

    def test_the_software_track_points_at_the_organisation(self) -> None:
        software = [track for track in VOLUNTEER_TRACKS if "Software" in track[0]]
        self.assertEqual(len(software), 1)
        self.assertEqual(software[0][2], GITHUB_ORG_URL)
