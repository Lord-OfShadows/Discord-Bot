import time
from collections import defaultdict, deque
from typing import Optional

import discord
from discord.ext import commands

from common import GUILD, BaseBot, register_basic_commands, run
from config import BotConfig
from utils import load_json_file, save_json_file

strikes = load_json_file(BotConfig.STRIKE_FILE, default={})
message_history = defaultdict(deque)  # user_id -> deque of message timestamps


async def safe_send(channel, *args, **kwargs):
    """Send a message, ignoring Discord errors (missing perms, deleted channel, ...)."""
    try:
        return await channel.send(*args, **kwargs)
    except discord.HTTPException:
        return None


async def safe_delete(message: discord.Message):
    try:
        await message.delete()
    except discord.HTTPException:
        pass


class Client(BaseBot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(command_prefix=BotConfig.COMMAND_PREFIX, intents=intents)

    async def on_message(self, message):
        author = message.author
        if author.bot:
            return

        channel = message.channel
        content = message.content or ""
        print(f'Message from {author} ({author.id}) in {getattr(channel, "name", "DM")}: {content}')

        # Profanity check
        content_lower = content.lower()
        if any(bw in content_lower for bw in BotConfig.BANNED_WORDS):
            await safe_delete(message)
            user_id = str(author.id)
            count = strikes[user_id] = strikes.get(user_id, 0) + 1
            save_json_file(BotConfig.STRIKE_FILE, strikes)
            await safe_send(channel, f"{author.mention}, that language is not allowed. Strike {count}/{BotConfig.STRIKES_TO_BAN}.", delete_after=8)
            await self.log_mod_action(f"Profanity: {author} ({author.id}) used banned word in {getattr(channel, 'mention', channel)}. Strike {count}.")
            if count >= BotConfig.STRIKES_TO_BAN and message.guild:
                try:
                    await message.guild.ban(author, reason="Exceeded profanity strikes")
                    await self.log_mod_action(f"Banned {author} for exceeding profanity strikes.")
                except discord.HTTPException as e:
                    await self.log_mod_action(f"Failed to ban {author}: {e}")
            return

        # Spam detection: keep only timestamps inside the window
        now = time.monotonic()
        history = message_history[author.id]
        history.append(now)
        while now - history[0] > BotConfig.SPAM_TIME_WINDOW:
            history.popleft()
        if len(history) >= BotConfig.SPAM_MESSAGE_LIMIT:
            await safe_delete(message)
            if message.guild:
                try:
                    await message.guild.ban(author, reason="Spam detected (automated)")
                    await safe_send(channel, f"{author.mention} has been banned for spamming.", delete_after=8)
                    await self.log_mod_action(f"Banned {author} for spamming ({len(history)} msgs in {BotConfig.SPAM_TIME_WINDOW}s).")
                except discord.HTTPException as e:
                    await self.log_mod_action(f"Failed to ban {author} for spam: {e}")
            else:
                await safe_send(channel, "Please stop spamming.", delete_after=8)
            history.clear()
            return

        if content.startswith("Hey"):
            await safe_send(channel, f"Hello There {author.mention}!")

        await self.process_commands(message)

    async def on_reaction_add(self, reaction, user):
        if not user.bot:
            await safe_send(reaction.message.channel, f"{user} reacted with {reaction.emoji}!")

    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            await safe_send(ctx, "Command not found.")
        elif isinstance(error, commands.MissingPermissions):
            await safe_send(ctx, "You don't have permission to run that command.")
        else:
            await safe_send(ctx, f"An error occurred: {error}")
            await self.log_mod_action(f"Command error by {ctx.author}: {error}")

    async def log_mod_action(self, message: str):
        if BotConfig.MOD_LOG_CHANNEL_ID and (ch := self.get_channel(BotConfig.MOD_LOG_CHANNEL_ID)):
            await safe_send(ch, f"[MOD LOG] {message}")


client = Client()
register_basic_commands(client)


# ---------------- SLASH COMMANDS ---------------- #
@client.tree.command(name="userinfo", description="Show information about a user", guild=GUILD)
async def userinfo(interaction: discord.Interaction, member: Optional[discord.Member] = None):
    target = member or interaction.user

    if not isinstance(target, discord.Member):
        try:
            target = await interaction.guild.fetch_member(target.id)
        except (AttributeError, discord.HTTPException):
            await interaction.response.send_message("I couldn't fetch that member.", ephemeral=True)
            return

    # Member.roles is ordered lowest -> highest with @everyone first
    roles = [role.name for role in reversed(target.roles[1:])]
    fmt = "%Y-%m-%d %H:%M:%S"
    joined_at = target.joined_at.strftime(fmt) if target.joined_at else "Unknown"

    embed = discord.Embed(title=f"User Info - {target}", color=discord.Color.blurple())
    embed.set_thumbnail(url=target.display_avatar.url)
    embed.add_field(name="Username", value=target.mention, inline=True)
    embed.add_field(name="ID", value=str(target.id), inline=True)
    embed.add_field(name="Bot", value="Yes" if target.bot else "No", inline=True)
    embed.add_field(name="Created On", value=target.created_at.strftime(fmt), inline=False)
    embed.add_field(name="Joined Server", value=joined_at, inline=False)
    embed.add_field(name="Roles", value=", ".join(roles) or "None", inline=False)

    await interaction.response.send_message(embed=embed)


# ---------------- BUTTON UI ---------------- #
class ButtonView(discord.ui.View):
    @discord.ui.button(label="Click Me!", style=discord.ButtonStyle.blurple, emoji="😊")
    async def button_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("You clicked a button!", ephemeral=True)

    @discord.ui.button(label="2nd Button", style=discord.ButtonStyle.red, emoji="🔥")
    async def button2_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("You are a good boy", ephemeral=True)

    @discord.ui.button(label="3rd Button", style=discord.ButtonStyle.green, emoji="😘")
    async def button3_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("You are a QT Pie", ephemeral=True)


@client.tree.command(name="button", description="Display a button", guild=GUILD)
async def button(interaction: discord.Interaction):
    await interaction.response.send_message("Here is a button!", view=ButtonView())


# ---------------- PING ---------------- #
@client.command(name="ping")
async def ping(ctx):
    await safe_send(ctx, f"Pong! Latency: {round(client.latency * 1000)}ms")


# ---------------- ADMIN / MODERATION COMMANDS ---------------- #
async def change_role(ctx, member: discord.Member, role_name: str, add: bool):
    role = discord.utils.get(ctx.guild.roles, name=role_name)
    if not role:
        await ctx.send("Role not found.")
        return
    verb, prep = ("added", "to") if add else ("removed", "from")
    action = member.add_roles if add else member.remove_roles
    try:
        await action(role, reason=f"Role {verb} by {ctx.author}")
    except discord.Forbidden:
        await ctx.send("I don't have permission to manage that role.")
    except discord.HTTPException as e:
        await ctx.send(f"Failed to {verb[:-1]} role: {e}")
    else:
        await ctx.send(f"{verb.capitalize()} role {role.name} {prep} {member.mention}.")
        await client.log_mod_action(f"{ctx.author} {verb} role {role.name} {prep} {member}.")


@client.command(name="addrole")
@commands.has_permissions(manage_roles=True)
async def addrole(ctx, member: discord.Member, *, role_name: str):
    await change_role(ctx, member, role_name, add=True)


@client.command(name="removerole")
@commands.has_permissions(manage_roles=True)
async def removerole(ctx, member: discord.Member, *, role_name: str):
    await change_role(ctx, member, role_name, add=False)


async def punish(ctx, member: discord.Member, reason: str, kick: bool):
    verb = "kicked" if kick else "banned"
    action = member.kick if kick else member.ban
    try:
        await action(reason=f"{reason} (by {ctx.author})")
    except discord.HTTPException as e:
        await ctx.send(f"Failed to {'kick' if kick else 'ban'}: {e}")
    else:
        await ctx.send(f"{member.mention} has been {verb}. Reason: {reason}")
        await client.log_mod_action(f"{ctx.author} {verb} {member}. Reason: {reason}")


@client.command(name="kick")
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason: str = "No reason provided"):
    await punish(ctx, member, reason, kick=True)


@client.command(name="ban")
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason: str = "No reason provided"):
    await punish(ctx, member, reason, kick=False)


@client.command(name="unban")
@commands.has_permissions(ban_members=True)
async def unban(ctx, *, member_tag: str):
    """Unban by user ID, username, or legacy username#discriminator."""
    name, _, discrim = member_tag.partition("#")
    try:
        async for entry in ctx.guild.bans(limit=None):
            user = entry.user
            if member_tag == str(user.id) or (user.name == name and (not discrim or user.discriminator == discrim)):
                await ctx.guild.unban(user)
                await ctx.send(f"Unbanned {user.mention}")
                await client.log_mod_action(f"{ctx.author} unbanned {user}.")
                return
        await ctx.send("User not found in ban list.")
    except discord.HTTPException as e:
        await ctx.send(f"Failed to unban: {e}")


@client.command(name="mention")
@commands.has_permissions(administrator=True)
async def mention(ctx, *, target: str):
    await safe_send(ctx, target)


# ---------------- RUN BOT ---------------- #
if __name__ == "__main__":
    run(client, title="Advanced Moderation Edition", width=60)
