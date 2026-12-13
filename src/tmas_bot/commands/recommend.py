"""
Book recommendation command for TMAS Academy.
"""

import json
import re
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands

from tmas_bot.constants import BOOKS_URL, FOOTER_TEXT, WEBSITE_URL

MAX_DISPLAY_TOPIC_LENGTH = 100

GENERIC_TITLE_WORDS = {
    "fundamentals",
    "strategies",
    "review",
    "book",
    "principles",
    "guide",
}

# The catalog lives in data/books.json so book authors can update it without
# touching command code. Keys keep their order: find_recommendations() walks
# BOOK_KEYWORDS in this order, and that order is the tie-break between books.
_DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "books.json"


def _load_catalog(path: Path = _DATA_FILE) -> tuple[dict[str, dict], dict[str, list[str]]]:
    with path.open(encoding="utf-8") as handle:
        payload = json.load(handle)

    books: dict[str, dict] = {}
    keywords: dict[str, list[str]] = {}
    for book_id, entry in payload.items():
        books[book_id] = {key: value for key, value in entry.items() if key != "keywords"}
        keywords[book_id] = list(entry["keywords"])
    return books, keywords


BOOKS, BOOK_KEYWORDS = _load_catalog()

SUBJECT_CHOICES = [
    app_commands.Choice(name="AMC 10/12", value="amc"),
    app_commands.Choice(name="AP Calculus AB", value="ace-ap-calculus-ab"),
    app_commands.Choice(name="AP Calculus BC", value="ace-ap-calculus-bc"),
    app_commands.Choice(name="AP Physics 1", value="ace-ap-physics-1"),
    app_commands.Choice(name="AP Physics C: Mechanics", value="ace-ap-physics-c"),
    app_commands.Choice(name="AP Chemistry", value="ace-ap-chemistry"),
    app_commands.Choice(name="AP Computer Science Principles", value="ace-ap-csp"),
    app_commands.Choice(name="AP Statistics", value="ace-ap-statistics"),
    app_commands.Choice(name="AP Biology", value="ace-ap-biology"),
    app_commands.Choice(name="AP Psychology", value="ace-ap-psychology"),
    app_commands.Choice(name="AP Human Geography", value="ace-ap-human-geography"),
    app_commands.Choice(name="Multivariable Calculus", value="ace-multivariable-calculus"),
    app_commands.Choice(
        name="Differential Equations and Linear Algebra",
        value="ace-differential-equations-and-linear-algebra",
    ),
]






MAX_AUTOCOMPLETE_CHOICES = 25


def suggest_topics(
    query: str,
    subject: str | None = None,
    limit: int = MAX_AUTOCOMPLETE_CHOICES,
) -> list[str]:
    """Keywords for the /recommend topic autocomplete.

    Empty text returns every keyword once. A chosen subject narrows the list to
    that book's keywords, and an unknown subject returns nothing, because the
    command would not use those keywords either.
    """
    if subject is not None:
        keywords = BOOK_KEYWORDS.get(subject)
        if keywords is None:
            return []
        pool = keywords
    else:
        pool = [keyword for keywords in BOOK_KEYWORDS.values() for keyword in keywords]

    text = " ".join(query.lower().split())
    seen: set[str] = set()
    suggestions: list[str] = []
    for keyword in pool:
        if keyword in seen or (text and text not in keyword):
            continue
        seen.add(keyword)
        suggestions.append(keyword)
        if len(suggestions) >= limit:
            break
    return suggestions


def _matches_term(term: str, text: str) -> bool:
    """Return True when term matches as a whole-word/phrase boundary inside text."""
    return re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text) is not None


MAX_AUTOCOMPLETE_CHOICES = 25


def suggest_topics(
    query: str,
    subject: str | None = None,
    limit: int = MAX_AUTOCOMPLETE_CHOICES,
) -> list[str]:
    """Keywords for the /recommend topic autocomplete.

    Empty text returns every keyword once. A chosen subject narrows the list to
    that book's keywords, and an unknown subject returns nothing, because the
    command would not use those keywords either.
    """
    if subject is not None:
        keywords = BOOK_KEYWORDS.get(subject)
        if keywords is None:
            return []
        pool = keywords
    else:
        pool = [keyword for keywords in BOOK_KEYWORDS.values() for keyword in keywords]

    text = " ".join(query.lower().split())
    seen: set[str] = set()
    suggestions: list[str] = []
    for keyword in pool:
        if keyword in seen or (text and text not in keyword):
            continue
        seen.add(keyword)
        suggestions.append(keyword)
        if len(suggestions) >= limit:
            break
    return suggestions


def find_recommendations(topic: str, subject: str | None = None):
    """Find books matching a student's topic and optional subject."""
    cleaned_topic = topic.strip()
    if not cleaned_topic:
        return []

    normalized_topic = " ".join(cleaned_topic.lower().split())
    matches = []

    for index, (book_id, keywords) in enumerate(BOOK_KEYWORDS.items()):
        if subject == "amc" and not book_id.startswith(("amc-10-12", "ace-amc")):
            continue

        if subject and subject != "amc" and book_id != subject:
            continue

        title_words = [
            word
            for word in re.findall(r"[a-z0-9]+", BOOKS[book_id]["title"].lower())
            if len(word) > 3 and word not in GENERIC_TITLE_WORDS
        ]

        search_terms = dict.fromkeys([*keywords, *title_words])
        score = sum(
            1 for term in search_terms if _matches_term(term, normalized_topic)
        )

        if score > 0:
            matches.append((score, index, book_id))

    matches.sort(key=lambda item: (-item[0], item[1]))
    return [BOOKS[book_id] for _, _, book_id in matches]


class Recommend(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="recommend",
        description="Find TMAS books related to a course or topic.",
    )
    @app_commands.describe(
        topic="What topic are you studying or struggling with?",
        subject="Optional: narrow your search to a specific course.",
    )
    @app_commands.choices(subject=SUBJECT_CHOICES)
    async def recommend(
        self,
        interaction: discord.Interaction,
        topic: str,
        subject: app_commands.Choice[str] | None = None,
    ):
        cleaned_topic = topic.strip()
        if not cleaned_topic:
            await interaction.response.send_message(
                "Please provide a topic or keyword to search for.",
                ephemeral=True,
            )
            return

        subject_value = subject.value if subject else None
        recommendations = find_recommendations(cleaned_topic, subject_value)

        if not recommendations:
            await interaction.response.send_message(
                (
                    "I couldn't find a matching book for that topic. "
                    "Try a different keyword or select a course to narrow "
                    "your search. You can also browse the "
                    f"[TMAS Academy website]({WEBSITE_URL})."
                ),
                ephemeral=True,
            )
            return

        display_topic = (
            f"{cleaned_topic[: MAX_DISPLAY_TOPIC_LENGTH - 3]}..."
            if len(cleaned_topic) > MAX_DISPLAY_TOPIC_LENGTH
            else cleaned_topic
        )

        embed = discord.Embed(
            title="📚 Your TMAS Book Recommendations",
            description=(
                f"Here are TMAS resources related to **{display_topic}**."
            ),
            color=discord.Color.blue(),
            url=BOOKS_URL,
        )

        for resource in recommendations[:5]:
            embed.add_field(
                name=f"📖 {resource['title']}",
                value=(
                    f"**Author(s):** {resource['author']}\n"
                    f"**Pages:** {resource['pages']}\n"
                    f"**Practice Problems:** {resource['problems']}\n"
                    f"{resource['description']}"
                ),
                inline=False,
            )

        embed.add_field(
            name="🌐 Explore TMAS Books",
            value=f"[Browse all our books!]({BOOKS_URL})",
            inline=False,
        )

        embed.set_footer(text=FOOTER_TEXT)

        await interaction.response.send_message(embed=embed)

    @recommend.autocomplete("topic")
    async def recommend_topic_autocomplete(
        self,
        interaction: discord.Interaction,
        current: str,
    ) -> list[app_commands.Choice[str]]:
        subject = (
            getattr(interaction.namespace, "subject", None)
            if interaction.namespace
            else None
        )
        return [
            app_commands.Choice(name=keyword, value=keyword)
            for keyword in suggest_topics(current, subject)
        ]


async def setup(bot: commands.Bot):
    await bot.add_cog(Recommend(bot))
