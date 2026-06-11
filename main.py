import discord
from discord import app_commands
from discord.ext import commands
import logging
from dotenv import load_dotenv
import sqlite3
import os

load_dotenv()
token = os.getenv('DISCORD_TOKEN')

DB_PATH = os.path.join(os.path.dirname(__file__), 'dashboard.db')

# Logging to file for discord.py
handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
handler.setLevel(logging.DEBUG)
logger = logging.getLogger('discord')
logger.setLevel(logging.DEBUG)
logger.addHandler(handler)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.presences = True

bot = commands.Bot(command_prefix='/', intents=intents)

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            'CREATE TABLE IF NOT EXISTS command_roles (guild_id TEXT NOT NULL, command TEXT NOT NULL, role_id TEXT NOT NULL, PRIMARY KEY (guild_id, command))'
        )
    print('Database initialized')

def get_role_mapping(guild_id, command):
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            'SELECT role_id FROM command_roles WHERE guild_id = ? AND command = ?',
            (guild_id, command),
        ).fetchone()
    return row[0] if row else None

def set_role_mapping(guild_id, command, role_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            'INSERT INTO command_roles (guild_id, command, role_id) VALUES (?, ?, ?) '
            'ON CONFLICT(guild_id, command) DO UPDATE SET role_id = excluded.role_id',
            (guild_id, command, role_id),
        )
        conn.commit()

async def user_has_role_for_command(interaction, command):
    if interaction.user.guild_permissions.administrator:
        return True
    role_id = get_role_mapping(str(interaction.guild.id), command)
    if role_id is None:
        return False
    return any(str(role.id) == role_id for role in interaction.user.roles)

@bot.event
async def on_ready():
    init_db()
    try:
        synced = await bot.tree.sync()
        print(f'Command tree synchronized: {len(synced)} commands')
        print(f'Available commands: {[cmd.name for cmd in bot.tree.get_commands()]}')
    except Exception as e:
        logger.exception('Error syncing command tree: %s', e)
        print(f'ERROR during sync: {e}')
    print(f'{bot.user} has connected to Discord!')


@bot.tree.command(name='membercount', description='Show the number of members in the server')
async def membercount(interaction: discord.Interaction):
    """Return the number of members in the server."""
    print(f'membercount command received from {interaction.user}')
    try:
        if interaction.guild is None:
            await interaction.response.send_message('This command only works in a server.')
            return
        total_members = interaction.guild.member_count
        embed = discord.Embed(
            title="Server Statistics",
            color=discord.Color.blue(),
            description=f"Member stats for {interaction.guild.name}",
        )
        embed.add_field(name="Member Count", value=str(total_members), inline=True)
        await interaction.response.send_message(embed=embed)
        print('Response sent')
    except Exception as e:
        print(f'ERROR in membercount: {e}')
        logger.exception('Error in membercount command: %s', e)
        try:
            await interaction.response.send_message(f'Error: {str(e)}')
        except Exception:
            print('Could not send error message')

@bot.tree.command(name='ban', description='Ban a member from the server')
@app_commands.describe(member='The member to ban', reason='Reason for ban')
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = 'No reason provided'):
    if interaction.guild is None:
        await interaction.response.send_message('This command only works in a server.', ephemeral=True)
        return
    if not await user_has_role_for_command(interaction, 'ban'):
        await interaction.response.send_message('You do not have permission to use this command.', ephemeral=True)
        return
    try:
        await interaction.guild.ban(member, reason=reason)
        await interaction.response.send_message(f'{member} has been banned. Reason: {reason}')
    except Exception as e:
        await interaction.response.send_message(f'Failed to ban {member}: {e}', ephemeral=True)

@bot.tree.command(name='kick', description='Kick a member from the server')
@app_commands.describe(member='The member to kick', reason='Reason for kick')
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = 'No reason provided'):
    if interaction.guild is None:
        await interaction.response.send_message('This command only works in a server.', ephemeral=True)
        return
    if not await user_has_role_for_command(interaction, 'kick'):
        await interaction.response.send_message('You do not have permission to use this command.', ephemeral=True)
        return
    try:
        await interaction.guild.kick(member, reason=reason)
        await interaction.response.send_message(f'{member} has been kicked. Reason: {reason}')
    except Exception as e:
        await interaction.response.send_message(f'Failed to kick {member}: {e}', ephemeral=True)

@bot.tree.command(name='unban', description='Unban a user from the server')
@app_commands.describe(user='The user to unban', reason='Reason for unban')
async def unban(interaction: discord.Interaction, user: discord.User, reason: str = 'No reason provided'):
    if interaction.guild is None:
        await interaction.response.send_message('This command only works in a server.', ephemeral=True)
        return
    if not await user_has_role_for_command(interaction, 'unban'):
        await interaction.response.send_message('You do not have permission to use this command.', ephemeral=True)
        return
    try:
        await interaction.guild.unban(user, reason=reason)
        await interaction.response.send_message(f'{user} has been unbanned. Reason: {reason}')
    except Exception as e:
        await interaction.response.send_message(f'Failed to unban {user}: {e}', ephemeral=True)


if __name__ == '__main__':
    if not token:
        logger.error('DISCORD_TOKEN environment variable not set. Exiting.')
        print('DISCORD_TOKEN not set. Check your .env file.')
    else:
        bot.run(token)