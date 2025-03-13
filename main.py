"""
This script starts the Discord bot by calling run() from discord_client.
It serves as the entry point to the application, indirectly initiating client setup and message processing as defined in discord_client and commands.
"""
from discord_client import run

if __name__ == '__main__':
    run()
