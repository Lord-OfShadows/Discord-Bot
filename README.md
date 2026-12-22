```
██████╗ ██╗███████╗ ██████╗ ██████╗ ██████╗ ██████╗     ██████╗  ██████╗ ████████╗
██╔══██╗██║██╔════╝██╔════╝██╔═══██╗██╔══██╗██╔══██╗    ██╔══██╗██╔═══██╗╚══██╔══╝
██║  ██║██║███████╗██║     ██║   ██║██████╔╝██║  ██║    ██████╔╝██║   ██║   ██║
██║  ██║██║╚════██║██║     ██║   ██║██╔══██╗██║  ██║    ██╔══██╗██║   ██║   ██║
██████╔╝██║███████║╚██████╗╚██████╔╝██║  ██║██████╔╝    ██████╔╝╚██████╔╝   ██║
╚═════╝ ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚═════╝     ╚═════╝  ╚═════╝    ╚═╝
```

A Discord moderation bot built with [discord.py](https://discordpy.readthedocs.io/). It filters banned words, bans spammers, gives out roles from emoji reactions, and has the usual kick/ban/role commands, plus a few slash-command demos (embeds, buttons, dropdowns).

## Contents

- [Two bots in one repo](#two-bots-in-one-repo)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Commands](#commands)
- [How auto-moderation works](#how-auto-moderation-works)
- [Reaction roles](#reaction-roles)
- [Project structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing) · [License](#license)

## Two bots in one repo

There are two entry points. Run **one** of them, not both at once with the same token.

| | `main.py` (basic) | `secondary.py` (moderation) |
|---|:---:|:---:|
| `/hello`, `/print`, `/embed`, `/menu` | ✅ | ✅ |
| `/colorrole` + reaction roles | ✅ | |
| `/userinfo`, `/button` | | ✅ |
| `!` prefix commands (kick, ban, roles…) | | ✅ |
| Profanity filter + strikes | | ✅ |
| Spam detection | | ✅ |
| Mod log channel | | ✅ |

The code they share (startup checks, command syncing, the basic slash commands) lives in `common.py`.

## Quick start

**You'll need:** Python 3.13+ and a bot application from the [Discord Developer Portal](https://discord.com/developers/applications).

### 1. Create the bot in Discord

1. In the Developer Portal, create an application, open **Bot**, and copy the **token**.
2. On the same page, turn on both **Privileged Gateway Intents**:
   - **Message Content Intent**, so the bot can read messages for the filter and the `!` commands
   - **Server Members Intent**, for `/userinfo` and member lookups

   The bot won't connect without them.
3. Under **OAuth2 → URL Generator**, tick `bot` and `applications.commands`, choose the [permissions](#bot-permissions) below, and open the generated link to invite the bot to your server.
4. In Discord, turn on **Settings → Advanced → Developer Mode**, then right-click your server and choose **Copy Server ID**.

### 2. Install

```bash
git clone https://github.com/Lord-OfShadows/Discord-Bot.git
cd Discord-Bot

python -m venv .venv
# Windows (PowerShell):  .\.venv\Scripts\Activate.ps1
# Windows (Git Bash):    source .venv/Scripts/activate
# Linux / macOS:         source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure

```bash
cp .env.example .env
```

Open `.env` and set at least `DISCORD_BOT_TOKEN` and `DISCORD_GUILD_ID`. Every setting is listed under [Configuration](#configuration).

### 4. Run

```bash
python secondary.py   # full moderation bot
# or
python main.py        # basic bot with reaction roles
```

You should see something like:

```
Discord Bot v1.0.0 - Advanced Moderation Edition
============================================================
Configuration Summary:
  Guild ID: 123456789012345678
  ...
============================================================
Starting bot...
✅ Logged in as YourBot#1234!
```

Slash commands are registered with your server each time the bot starts, so they show up straight away. If they don't, restart your Discord client.

## Configuration

All settings come from `.env` and are loaded by `config.py`.

| Variable | What it does | Default |
|---|---|---|
| `DISCORD_BOT_TOKEN` | The bot's login token. **Keep it secret.** | *required* |
| `DISCORD_GUILD_ID` | The ID of the server the slash commands are registered in | *required* |
| `MOD_LOG_CHANNEL_ID` | Channel ID where moderation actions are logged | *off* |
| `BANNED_WORDS` | Comma-separated words, e.g. `word1, word2` (spaces and case don't matter) | *empty* |
| `SPAM_TIME_WINDOW` | Length of the spam window, in seconds | `7` |
| `SPAM_MESSAGE_LIMIT` | Sending this many messages within the window counts as spam | `5` |
| `STRIKES_TO_BAN` | Number of banned-word strikes before an automatic ban | `3` |
| `COMMAND_PREFIX` | Prefix for text commands | `!` |

If either required value is missing, the bot stops at startup and tells you which one.

### Bot permissions

| Permission | Used for |
|---|---|
| View Channels, Send Messages, Read Message History | Basic operation |
| Manage Messages | Deleting banned words and spam |
| Kick Members / Ban Members | `!kick`, `!ban`, `!unban`, automatic bans |
| Manage Roles | Reaction roles, `!addrole`, `!removerole` |
| Add Reactions, Embed Links | `/colorrole`, embeds |

> **Role order matters.** In **Server Settings → Roles**, the bot can only manage roles and members that sit *below* its own role, so drag the bot's role above everything it should manage.

## Commands

### Slash commands

| Command | What it does | Who can use it | Bot |
|---|---|---|---|
| `/hello` | Says hello to you | Everyone | both |
| `/print <text>` | Repeats your text | Everyone | both |
| `/embed` | Shows an example embed | Everyone | both |
| `/menu` | Shows a dropdown menu | Everyone | both |
| `/userinfo [member]` | Shows a member's ID, account age, join date and roles | Everyone | secondary |
| `/button` | Shows three example buttons | Everyone | secondary |
| `/colorrole` | Posts the colour-role picker | Administrator | main |

### Prefix commands (`secondary.py` only)

| Command | What it does | Permission needed |
|---|---|---|
| `!ping` | Shows the bot's latency | Everyone |
| `!addrole @user <role name>` | Gives a member a role | Manage Roles |
| `!removerole @user <role name>` | Takes a role from a member | Manage Roles |
| `!kick @user [reason]` | Kicks a member | Kick Members |
| `!ban @user [reason]` | Bans a member | Ban Members |
| `!unban <user>` | Unbans by user ID, username, or old-style `name#1234` | Ban Members |
| `!mention <text>` | Makes the bot post your text (for example to ping a role) | Administrator |

Kicks, bans, unbans and role changes are also posted to the mod log channel if you set one.

## How auto-moderation works

`secondary.py` checks every message from a human in this order:

```
  new message
       │
       ▼
 ┌──────────────────┐  yes   delete it ─► strike +1 (saved to strikes.json)
 │ has banned word? │ ─────►      │
 └──────────────────┘             ▼
       │ no               strikes ≥ STRIKES_TO_BAN ? ──yes──► ban
       ▼
 ┌──────────────────┐  yes
 │ too many msgs in │ ─────► delete it ─► ban immediately (no strikes)
 │ the time window? │
 └──────────────────┘
       │ no
       ▼
  greeting check ("Hey") ─► run ! commands
```

**Profanity filter**
- Case-insensitive. It matches words **inside** other words too: banning `ass` also catches `class`. Pick your list with that in mind.
- Strikes are stored in `strikes.json`, so they survive restarts. To reset someone, delete their entry from the file while the bot is stopped.

**Spam detection**
- Each user's recent message times are kept in memory. If someone sends `SPAM_MESSAGE_LIMIT` messages within `SPAM_TIME_WINDOW` seconds, they're **banned on the spot**. In DMs the bot only warns.
- The defaults (5 messages in 7 seconds) are fairly strict. Raise the limit if your server chats fast.

> ⚠️ Auto-moderation applies to **everyone, admins included**. Test it on an alt account before you rely on it.

## Reaction roles

`main.py` only.

1. Create roles named exactly **Red**, **Green**, **Blue**, **Yellow** and **Pink**.
2. Run `/colorrole` in the channel where the picker should appear.
3. Members react with 🟥 🟩 🟦 🟨 🩷 to get a role, and remove the reaction to lose it.

The bot remembers the picker message only until it restarts. After a restart, run `/colorrole` again to post a new one.

## Project structure

```
Discord-Bot/
├── main.py            # Basic bot: reaction roles + demo slash commands
├── secondary.py       # Moderation bot: filter, spam detection, ! commands
├── common.py          # Shared code: config checks, base bot, basic slash commands, startup banner
├── config.py          # Reads and checks settings from .env
├── utils.py           # Helpers for reading and writing JSON, formatting text
├── __version__.py     # Version number
├── requirements.txt   # Pinned dependencies
├── .env.example       # Settings template: copy to .env
├── strikes.json       # Strike counts (created automatically, git-ignored)
├── CONTRIBUTING.md
└── LICENSE
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `Guild ID not found or invalid` at startup | Set `DISCORD_GUILD_ID` in `.env`. The name must be exactly that, not `SERVER_ID` or `GUILD_ID`. |
| `PrivilegedIntentsRequired` error | Turn on the Message Content and Server Members intents in the Developer Portal (see [step 1](#1-create-the-bot-in-discord)). |
| Slash commands don't appear | Check that the guild ID is correct and that the invite included `applications.commands`. Then restart your Discord client. |
| `Missing Permissions` / `Forbidden` errors | Give the bot the permission it needs, and move its role above the roles and members it manages. |
| Reaction roles do nothing | The role names must match exactly. Also, after a bot restart you need to run `/colorrole` again. |
| Banned words aren't deleted | Make sure you're running `secondary.py` and that the bot has Manage Messages. |
| `ModuleNotFoundError: discord` | Activate the virtual environment, then run `pip install -r requirements.txt`. |
| Emoji crash on Windows (`UnicodeEncodeError`) | Already handled in `common.py`. If you still see it, update to the latest code. |

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). In short: fork the repo, create a `feature/…` branch, commit your changes, and open a pull request.

**Never commit your `.env` file.** It's already in `.gitignore`. If your token ever leaks, reset it in the Developer Portal right away.

## License

MIT. See [LICENSE](LICENSE).
