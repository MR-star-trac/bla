# Main.py
import discord
from discord.ext import commands
import random
import database  # Importiert das Datenbank-Modul

# --- Bot-Setup ---
intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

# --- Event-Handler ---
@bot.event
async def on_ready():
    """Wird ausgeführt, wenn der Bot erfolgreich mit Discord verbunden ist."""
    print(f'Bot ist eingeloggt als {bot.user}')
    database.init_db()  # Initialisiert die DB über das neue Modul

@bot.event
async def on_message(message):
    """Wird für jede Nachricht aufgerufen, die der Bot sehen kann."""
    if message.author.bot:
        return

    xp_to_add = random.randint(15, 25)
    # Ruft die Funktion auf, um XP zu aktualisieren und ein mögliches neues Level zu erhalten
    new_level = database.update_user_xp(message.author.id, xp_to_add)

    if new_level is not None:
        await message.channel.send(f'Herzlichen Glückwunsch {message.author.mention}! Du hast Level {new_level} erreicht!')

    await bot.process_commands(message)

# --- Befehle ---
@bot.command()
async def leaderboard(ctx, limit: int = 10):
    """Zeigt die Bestenliste der Benutzer mit den meisten XP an."""
    if limit > 25: # Begrenzung, um Spam zu vermeiden
        limit = 25

    leaderboard_data = database.get_leaderboard(limit)

    if not leaderboard_data:
        await ctx.send("Noch niemand hat XP gesammelt.")
        return

    embed = discord.Embed(title=f"🏆 Bestenliste - Top {len(leaderboard_data)}", color=discord.Color.gold())

    description = ""
    for i, entry in enumerate(leaderboard_data):
        user_id, xp, level = entry
        # Versuche, das Mitgliedsobjekt abzurufen, um den Namen zu bekommen
        member = ctx.guild.get_member(user_id)
        member_name = member.name if member else f"User-ID: {user_id}"
        description += f"**{i+1}. {member_name}** - Level {level} ({xp} XP)\n"

    embed.description = description
    await ctx.send(embed=embed)


@bot.command()
async def rank(ctx, member: discord.Member = None):
    """Zeigt den aktuellen Level und die XP eines Benutzers an."""
    target_member = member or ctx.author

    # Ruft die Benutzerdaten aus dem Datenbank-Modul ab
    user_data = database.get_user_rank(target_member.id)

    if user_data is None:
        await ctx.send(f'{target_member.mention} hat noch keine XP gesammelt.')
        return

    xp, level = user_data
    # Ruft die Formel für benötigte XP aus dem Datenbank-Modul ab
    xp_needed = database.get_xp_for_level(level)

    embed = discord.Embed(
        title=f'Rang von {target_member.name}',
        color=discord.Color.blue()
    )
    embed.add_field(name="Level", value=level, inline=True)
    embed.add_field(name="XP", value=f'{xp} / {xp_needed}', inline=True)
    embed.set_thumbnail(url=target_member.display_avatar.url)

    await ctx.send(embed=embed)

# --- Bot starten ---
# Ersetze 'DEIN_BOT_TOKEN' durch deinen tatsächlichen Bot-Token
