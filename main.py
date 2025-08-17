import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
import datetime
import asyncio

load_dotenv()

bot = commands.Bot(command_prefix='/', intents=discord.Intents.all())

@bot.event
async def on_ready():
    bot.uptime = datetime.datetime.now()
    print(f'Bot connected as{bot.user.name}')
    try:
        synced = await bot.tree.sync()
        print(f"Synchronized commands: {len(synced)}")
    except Exception as e:
        print(f"Error synchronizing commands: {e}")

async def load_extensions():
    try:
        for filename in os.listdir('./cogs'):
            if filename.endswith('.py'):
                try:
                    await bot.load_extension(f'cogs.{filename[:-3]}')
                    print(f"Cog loaded: {filename[:-3]}")
                except Exception as e:
                    print(f"Error loading {filename[:-3]}: {e}")
        
        for subfolder in os.listdir('./cogs'):
            subfolder_path = os.path.join('./cogs', subfolder)
            if os.path.isdir(subfolder_path) and subfolder != 'config': 
                for filename in os.listdir(subfolder_path):
                    if filename.endswith('.py'):
                        try:
                            await bot.load_extension(f'cogs.{subfolder}.{filename[:-3]}')
                            print(f"Cog loaded: {subfolder}.{filename[:-3]}")
                        except Exception as e:
                            print(f"Error loading {subfolder}.{filename[:-3]}: {e}")
    except Exception as e:
        print(f"General error loading cogs: {e}")

async def main():
    try:
        async with bot:
            await load_extensions()
            await bot.start(os.getenv('DISCORD_TOKEN'))
    except KeyboardInterrupt:
        print("Bot stopped manually")
    except Exception as e:
        print(f"Error running the bot: {e}")

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Application closed")
    except Exception as e:
        print(f"Critical error: {e}")