"""Main entry point for the TMAS Academy Community Bot."""

import logging

import discord
from discord import app_commands
from discord.ext import commands

from tmas_bot.config import load_config

logger = logging.getLogger("tmas_community_bot")

EXTENSIONS: tuple[str, ...] = (
    "tmas_bot.commands.help",
    "tmas_bot.commands.resources",
    "tmas_bot.commands.about",
    "tmas_bot.commands.website",
    "tmas_bot.commands.recommend",
    "tmas_bot.commands.volunteer",
    "tmas_bot.commands.server_info",
    "tmas_bot.commands.rules",
    "tmas_bot.commands.ping",
)


class TMASBot(commands.Bot):
    """Discord bot client for the TMAS Academy community server."""

    def __init__(self, guild_id: int):
        intents = discord.Intents.default()
        super().__init__(
            command_prefix="!",
            intents=intents,
        )
        self.guild_id = guild_id
        self.tree.on_error = self.on_app_command_error

    async def setup_hook(self) -> None:
        """Load extensions and synchronize guild commands."""
        for extension in EXTENSIONS:
            await self.load_extension(extension)

        guild = discord.Object(id=self.guild_id)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)

        logger.info("Bot extensions loaded and commands synchronized.")

    async def on_ready(self) -> None:
        logger.info("Logged in as %s", self.user)

    async def on_app_command_error(
        self,
        interaction: discord.Interaction,
        error: app_commands.AppCommandError,
    ) -> None:
        """Send an ephemeral fallback response for slash command failures."""
        if isinstance(error, app_commands.MissingPermissions):
            message = "You do not have permission to run this command."
        elif isinstance(error, app_commands.NoPrivateMessage):
            message = "This command can only be used inside a server."
        else:
            logger.exception("Unhandled error in app command", exc_info=error)
            message = "An unexpected error occurred while running this command."

        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)


def main() -> None:
    """Configure logging, validate settings, and start the bot."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    settings = load_config()
    bot = TMASBot(guild_id=settings.guild_id)
    bot.run(settings.discord_token)


if __name__ == "__main__":
    main()
