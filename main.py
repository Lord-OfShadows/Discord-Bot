import discord

from common import GUILD, BaseBot, register_basic_commands, run
from config import BotConfig

# emoji -> role name for the reaction-role message
REACTION_ROLES = {
    "🟥": "Red",
    "🟩": "Green",
    "🟦": "Blue",
    "🟨": "Yellow",
    "🩷": "Pink",
}


# ---------------- BOT CLIENT ---------------- #
class Client(BaseBot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(command_prefix=BotConfig.COMMAND_PREFIX, intents=intents)
        self.colour_role_message_id = None

    async def on_message(self, message):
        print(f"Message from {message.author}: {message.content}")
        if message.author == self.user:
            return
        if message.content.startswith("Hey"):
            await message.channel.send(f"Hello There {message.author.mention}!")

    async def _update_reaction_role(self, reaction, user, add: bool):
        if user.bot:
            return
        channel = reaction.message.channel
        await channel.send(f"{user} {'reacted with' if add else 'removed their reaction'} {reaction.emoji}!")

        guild = reaction.message.guild
        role_name = REACTION_ROLES.get(str(reaction.emoji))
        if not guild or not role_name or reaction.message.id != self.colour_role_message_id:
            return

        role = discord.utils.get(guild.roles, name=role_name)
        if not role:
            await channel.send(f"Role {role_name} not found.")
        elif add:
            await user.add_roles(role)
            await channel.send(f"{user} has been given the {role_name} role!")
        else:
            await user.remove_roles(role)
            await channel.send(f"{user} has been removed from the {role_name} role!")

    async def on_reaction_add(self, reaction, user):
        await self._update_reaction_role(reaction, user, add=True)

    async def on_reaction_remove(self, reaction, user):
        await self._update_reaction_role(reaction, user, add=False)


client = Client()
register_basic_commands(client)


# ---------------- SLASH COMMANDS ---------------- #
@client.tree.command(name="colorrole", description="Create a message that lets the users pick color role", guild=GUILD)
async def color_role(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("You do not have permission to use this command.", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)

    description = "React to the message to become the Power Ranger you want to become:\n" + "".join(
        f"{emoji} {name}\n" for emoji, name in REACTION_ROLES.items()
    )
    embed = discord.Embed(title="Pick The Color You Want!", description=description, color=discord.Color.blurple())

    # send the embed in the channel (not ephemeral)
    message = await interaction.channel.send(embed=embed)
    for emoji in REACTION_ROLES:
        await message.add_reaction(emoji)
    client.colour_role_message_id = message.id

    await interaction.followup.send("Color role message created successfully!", ephemeral=True)


# ---------------- RUN BOT ---------------- #
if __name__ == "__main__":
    run(client)
