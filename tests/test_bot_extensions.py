import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import discord
from discord import app_commands
from discord.ext import commands

from tmas_bot import bot as community_bot


class BotExtensionsTests(unittest.IsolatedAsyncioTestCase):
    def test_all_command_modules_are_registered(self) -> None:
        commands_dir = (
            Path(__file__).resolve().parent.parent
            / "src"
            / "tmas_bot"
            / "commands"
        )
        discovered = sorted(
            f"tmas_bot.commands.{path.stem}"
            for path in commands_dir.glob("*.py")
            if path.stem != "__init__"
        )

        self.assertEqual(sorted(community_bot.EXTENSIONS), discovered)

    async def test_extensions_load_and_register_all_commands(self) -> None:
        client = commands.Bot(
            command_prefix="!",
            intents=discord.Intents.default(),
        )
        try:
            for extension in community_bot.EXTENSIONS:
                await client.load_extension(extension)

            names = sorted(command.name for command in client.tree.get_commands())
        finally:
            await client.close()

        self.assertEqual(
            names,
            [
                "about",
                "help",
                "ping",
                "recommend",
                "resources",
                "rules",
                "server_info",
                "volunteer",
                "website",
            ],
        )

    async def test_on_app_command_error_sends_ephemeral_response(self) -> None:
        client = community_bot.TMASBot(guild_id=12345)
        try:
            interaction = MagicMock(spec=discord.Interaction)
            interaction.response = MagicMock()
            interaction.response.is_done.return_value = False
            interaction.response.send_message = AsyncMock()
            interaction.followup = MagicMock()
            interaction.followup.send = AsyncMock()

            await client.on_app_command_error(
                interaction,
                app_commands.NoPrivateMessage(),
            )
            interaction.response.send_message.assert_awaited_once()
            self.assertTrue(
                interaction.response.send_message.call_args.kwargs["ephemeral"]
            )

            interaction.response.is_done.return_value = True
            await client.on_app_command_error(
                interaction,
                app_commands.MissingPermissions(["manage_guild"]),
            )
            interaction.followup.send.assert_awaited_once()
            self.assertTrue(
                interaction.followup.send.call_args.kwargs["ephemeral"]
            )
        finally:
            await client.close()


if __name__ == "__main__":
    unittest.main()
