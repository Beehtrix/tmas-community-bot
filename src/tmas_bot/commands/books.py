"""
Books command for the TMAS Academy Community Bot.

Members can browse the whole catalog grouped by subject area, without leaving
Discord. The titles come from the shared catalog in recommend.py, so a new book
appears here as soon as it is added there.
"""

import discord
from discord import app_commands
from discord.ext import commands

from tmas_bot.commands.recommend import BOOKS
from tmas_bot.constants import BOOKS_URL, FOOTER_TEXT

BOOK_GROUPS: dict[str, list[str]] = {
    "Competition Math": ["amc-10-12-key", "ace-amc-10-12"],
    "AP Math & CS": [
        "ace-ap-calculus-ab",
        "ace-ap-calculus-bc",
        "ace-multivariable-calculus",
        "ace-differential-equations-and-linear-algebra",
        "ace-ap-csp",
        "ace-ap-statistics",
    ],
    "AP Sciences": [
        "ace-ap-physics-1",
        "ace-ap-physics-c",
        "ace-ap-chemistry",
        "ace-ap-biology",
    ],
    "Social Sciences": ["ace-ap-psychology", "ace-ap-human-geography"],
}


def books_by_group(group: str) -> list[str]:
    """One line per book in `group`: the title, then its page count."""
    return [
        f"**{BOOKS[book_id]['title']}** — {BOOKS[book_id]['pages']} pages"
        for book_id in BOOK_GROUPS.get(group, [])
    ]


class Books(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="books",
        description="Browse the full TMAS Academy book catalog by subject area.",
    )
    async def books(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📚 TMAS Academy Book Catalog",
            description=(
                f"{len(BOOKS)} study guides, grouped by subject area. "
                f"Browse them all at {BOOKS_URL}."
            ),
            color=discord.Color.blue(),
        )

        for group in BOOK_GROUPS:
            embed.add_field(
                name=group,
                value="\n".join(books_by_group(group)) or "None yet.",
                inline=False,
            )

        embed.set_footer(text=FOOTER_TEXT)
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Books(bot))
