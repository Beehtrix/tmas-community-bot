"""
Volunteer command for the TMAS Academy Community Bot.

New members often ask how they can help. The answer is three tracks, and this
command keeps them in one place with the links that matter.
"""

import discord
from discord.ext import commands
from discord import app_commands

from tmas_bot.constants import FOOTER_TEXT, WEBSITE_URL

GITHUB_ORG_URL = "https://github.com/TMAS-Academy"

VOLUNTEER_TRACKS: tuple[tuple[str, str, str], ...] = (
    (
        "📝 Study Guide Writing",
        "Draft chapters, check solutions and fix errors in the TMAS book series.",
        "Ask in #study-guides",
    ),
    (
        "💻 Open Source Software",
        "Check the TMAS Academy repositories for issues labelled good first issue.",
        GITHUB_ORG_URL,
    ),
    (
        "📣 Outreach",
        "Help a school or club start with the free books, and report what worked.",
        WEBSITE_URL,
    ),
)


class Volunteer(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="volunteer",
        description="Learn how to contribute to TMAS Academy books, software and outreach.",
    )
    async def volunteer(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="🤝 Volunteer with TMAS Academy",
            description=(
                "TMAS Academy is built by students and volunteers. "
                f"Pick a track and start there — full details at {WEBSITE_URL}"
            ),
            color=discord.Color.green(),
        )

        for name, description, where in VOLUNTEER_TRACKS:
            embed.add_field(name=name, value=f"{description}\n{where}", inline=False)

        embed.set_footer(text=FOOTER_TEXT)
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Volunteer(bot))
