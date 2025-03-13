import discord
from config import DISCORD_TOKEN
from commands import process_message

intents = discord.Intents.default()
intents.messages = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user}')

@client.event
async def on_message(message):
    await process_message(client, message)


def run():
    client.run(DISCORD_TOKEN) 