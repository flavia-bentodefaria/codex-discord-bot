"""Discord Client Module

Initializes the Discord bot client, sets up event handlers (on_ready, on_message), and provides a run() function to start the bot using configuration from config.py.
This module centralizes the handling of Discord events and delegates message processing to the commands module.
"""
import discord
from config import DISCORD_TOKEN
from commands import process_message

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.messages = True
intents.guild_messages = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user}')

@client.event
async def on_message(message):
    await process_message(client, message)


def run():
    client.run(DISCORD_TOKEN) 