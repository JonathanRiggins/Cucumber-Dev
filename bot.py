import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

bot = commands.Bot(command_prefix="!")

@bot.event
async def on_ready():
    print('Bot has logged in.')
    bot.load_extension('cogs.music')
    bot.load_extension('cogs.hangman')

bot.run(os.getenv('BOT_TOKEN'))
