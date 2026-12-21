"""
Pieces shared by both bot entry points (main.py and secondary.py).
"""
import sys

import discord
from discord.ext import commands

from config import BotConfig
from __version__ import __version__

# Windows consoles/pipes default to cp1252, which can't print emoji in logs or messages
for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8", errors="replace")

BotConfig.validate()
GUILD = discord.Object(id=BotConfig.GUILD_ID)


class BaseBot(commands.Bot):
    """Bot that syncs its guild slash commands once, before connecting."""

    async def setup_hook(self):
        await self.tree.sync(guild=GUILD)

    async def on_ready(self):
        print(f"✅ Logged in as {self.user}!")


# ---------------- DROPDOWN MENU ---------------- #
class Menu(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label=f"Option {i}", description=f"This is option {i}", emoji=emoji)
            for i, emoji in enumerate("🍎🍌🍇", start=1)
        ]
        super().__init__(placeholder="Please choose an option", options=options)

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"You selected: **{self.values[0]}**", ephemeral=True)


class MenuView(discord.ui.View):
    def __init__(self, *, timeout=180):
        super().__init__(timeout=timeout)
        self.add_item(Menu())


# ---------------- BASIC SLASH COMMANDS ---------------- #
def register_basic_commands(bot: commands.Bot) -> None:
    """Register the /hello, /print, /embed and /menu slash commands."""
    tree = bot.tree

    @tree.command(name="hello", description="Say Hello!", guild=GUILD)
    async def say_hello(interaction: discord.Interaction):
        await interaction.response.send_message(f"Hello {interaction.user.mention}!")

    @tree.command(name="print", description="Print whatever you say", guild=GUILD)
    async def printer(interaction: discord.Interaction, printer: str):
        await interaction.response.send_message(printer)

    @tree.command(name="embed", description="Embed Demo!", guild=GUILD)
    async def embed(interaction: discord.Interaction):
        embed = discord.Embed(
            title="I am a Title",
            url="https://www.reddit.com/r/mushokutensei/",
            description="I am the description",
            color=discord.Color.red(),
        )
        embed.set_thumbnail(url="https://static.wikia.nocookie.net/mushoku-tensei/images/5/54/Rudeus_Greyrat_Anime.png")
        embed.add_field(name="Field 1", value="This is field 1", inline=False)
        await interaction.response.send_message(embed=embed)

    @tree.command(name="menu", description="Display a dropdown menu", guild=GUILD)
    async def menu(interaction: discord.Interaction):
        await interaction.response.send_message("Here is a menu:", view=MenuView())


def run(bot: commands.Bot, title: str = "", width: int = 50) -> None:
    """Print the startup banner and run the bot."""
    print(f"Discord Bot v{__version__}{f' - {title}' if title else ''}")
    print("=" * width)
    print("Configuration Summary:")
    for key, value in BotConfig.get_summary().items():
        print(f"  {key}: {value}")
    print("=" * width)
    print("Starting bot...")
    bot.run(BotConfig.BOT_TOKEN)
