"""
Module to handle Discord client events.
It initializes the client, registers event handlers (on_ready, on_message),
and provides a run() function to start the bot using configurations from config and handlers from commands.
This module is used as part of the bot startup; it is invoked by main.py to initialize the client and delegates message processing to commands.py.
"""
import discord
from config import DISCORD_TOKEN
from commands import process_message

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user}')

@client.event
async def on_message(message):
    await process_message(client, message)


def run():
    client.run(DISCORD_TOKEN) 