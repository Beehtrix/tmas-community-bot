import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock

from tmas_bot.commands.about import About
from tmas_bot.commands.help import Help
from tmas_bot.commands.ping import Ping
from tmas_bot.commands.recommend import Recommend
from tmas_bot.commands.resources import Resources
from tmas_bot.commands.rules import Rules
from tmas_bot.commands.server_info import ServerInfo
from tmas_bot.commands.website import Website

UTC_TZ = timezone(timedelta(0))


def make_interaction(
    *,
    in_guild: bool = True,
    member_count: int | None = 120,
) -> MagicMock:
    interaction = MagicMock()
    interaction.response = MagicMock()
    interaction.response.is_done.return_value = False
    interaction.response.send_message = AsyncMock()
    interaction.followup = MagicMock()
    interaction.followup.send = AsyncMock()

    if in_guild:
        guild = MagicMock()
        guild.name = "TMAS Academy"
        guild.id = 987654321
        guild.member_count = member_count
        guild.created_at = datetime(2025, 1, 15, tzinfo=UTC_TZ)
        guild.icon = None
        interaction.guild = guild
    else:
        interaction.guild = None

    return interaction


class CommandTests(unittest.IsolatedAsyncioTestCase):
    async def test_ping_finite_and_nan_latency(self) -> None:
        mock_bot = MagicMock()
        cog = Ping(mock_bot)

        mock_bot.latency = 0.042
        ok_interaction = make_interaction()
        await cog.ping.callback(cog, ok_interaction)
        ok_embed = ok_interaction.response.send_message.call_args.kwargs["embed"]
        self.assertEqual(ok_embed.fields[0].value, "`42 ms`")

        mock_bot.latency = float("nan")
        nan_interaction = make_interaction()
        await cog.ping.callback(cog, nan_interaction)
        nan_embed = nan_interaction.response.send_message.call_args.kwargs["embed"]
        self.assertEqual(nan_embed.fields[0].value, "Measuring...")

    async def test_server_info_counts_and_dm_guard(self) -> None:
        cog = ServerInfo(MagicMock())

        with_count = make_interaction(in_guild=True, member_count=1250)
        await cog.server_info.callback(cog, with_count)
        embed = with_count.response.send_message.call_args.kwargs["embed"]
        self.assertEqual(embed.fields[0].value, "1,250")

        without_count = make_interaction(in_guild=True, member_count=None)
        await cog.server_info.callback(cog, without_count)
        none_embed = without_count.response.send_message.call_args.kwargs["embed"]
        self.assertEqual(none_embed.fields[0].value, "Unavailable")

        outside_guild = make_interaction(in_guild=False)
        await cog.server_info.callback(cog, outside_guild)
        outside_guild.response.send_message.assert_awaited_once_with(
            "This command can only be used inside a server.",
            ephemeral=True,
        )

    async def test_recommend_command_responses_and_truncation(self) -> None:
        cog = Recommend(MagicMock())

        blank = make_interaction()
        await cog.recommend.callback(cog, blank, "   ", None)
        self.assertTrue(blank.response.send_message.call_args.kwargs["ephemeral"])

        no_match = make_interaction()
        await cog.recommend.callback(cog, no_match, "unknown topic xyz", None)
        self.assertTrue(no_match.response.send_message.call_args.kwargs["ephemeral"])

        valid = make_interaction()
        await cog.recommend.callback(cog, valid, "derivatives", None)
        valid_embed = valid.response.send_message.call_args.kwargs["embed"]
        self.assertIn("derivatives", valid_embed.description)

        long_topic = "derivatives " * 15
        truncated = make_interaction()
        await cog.recommend.callback(cog, truncated, long_topic, None)
        trunc_embed = truncated.response.send_message.call_args.kwargs["embed"]
        start = trunc_embed.description.index("**") + 2
        end = trunc_embed.description.rindex("**")
        displayed = trunc_embed.description[start:end]
        self.assertEqual(len(displayed), 100)
        self.assertTrue(displayed.endswith("..."))

    async def test_static_info_commands_send_embeds(self) -> None:
        bot = MagicMock()
        cases = [
            (About(bot), "about"),
            (Help(bot), "help"),
            (Resources(bot), "resources"),
            (Rules(bot), "rules"),
            (Website(bot), "website"),
        ]

        for cog, method_name in cases:
            with self.subTest(command=method_name):
                interaction = make_interaction()
                command = getattr(cog, method_name)
                await command.callback(cog, interaction)
                embed = interaction.response.send_message.call_args.kwargs["embed"]
                self.assertTrue(embed.title)


if __name__ == "__main__":
    unittest.main()
