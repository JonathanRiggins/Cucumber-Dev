from discord.ext import commands
from discord import Embed
import discord

HANGMAN_PICS = ['''
   +---+
   |
   |
   |
      ====''', '''
   +---+
   |   O
   |
   |
      ====''', '''
   +---+
   |   O
   |   |
   |
      ====''', '''
   +---+
   |   O
   |  /|
   |
      ====''', '''
   +---+
   |   O
   |  /|\
   |
      ====''', '''
   +---+
   |   O
   |  /|\
   |  /
      ====''', '''
   +---+
   |   O
   |  /|\
   |  / \
      ====''']

class Hangman(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.states = {}

    def get_state(self, guild):
        #Gets the state for `guild`, creating it if it does not exist.
        if guild.id in self.states:
            return self.states[guild.id]
        else:
            self.states[guild.id] = GuildState()
            return self.states[guild.id]

    @commands.group(name="hangman", invoke_without_command=True)
    @commands.guild_only()
    async def hangman(self, ctx):
        game = self.get_state(ctx.guild)
        embed = Embed()
        embed.title = 'HangMan Command'
        embed.description = 'Use !hangman create to start a new game\n Use !hangman destroy to close your current game\n {}'.format(game.running)
        await ctx.send(embed=embed)

    @hangman.command(name='create')
    @commands.guild_only()
    async def hangman_create(self, ctx):
        member = ctx.author
        game = self.get_state(ctx.guild)
        game.channel = ctx.channel
        if not member.dm_channel:
            await member.create_dm()
            await member.dm_channel.send('What do you want your word to be?')
        else:
            await member.dm_channel.send('What do you want your word to be?')

        def check(m):
            return m.content and m.channel == member.dm_channel and self.bot.user != ctx.author


        msg = await self.bot.wait_for('message', check=check)
        await member.dm_channel.send('You\'re word is {}'.format(msg.content))
        game.word = msg.content
        game.word_list = list(game.word)
        game.blanks = '-' * len(game.word)
        game.blanks_list = list(game.blanks)
        game.running = 'true'
        game.gameMsg = await ctx.send(embed=self.gameEmbed(ctx))

    def gameEmbed(self, ctx):
        game = self.get_state(ctx.guild)
        embed = Embed()
        embed.title = 'Hangman: Guess the letters in chat'
        embed.description = f'{HANGMAN_PICS[game.missedLetters]}'
        embed.add_field(name = f'{"".join(self.getCorrect(ctx))}', value = f'{"".join(str(game.wrong_list))}')
        return embed

    def getCorrect(self, ctx):
        game = self.get_state(ctx.guild)
        word_completion = ''
        for n, c in enumerate(game.word_list):
            if c in game.guessList:
                game.blanks_list[n] = c
        return game.blanks_list

    @commands.command(aliases=['g'])
    @commands.guild_only()
    async def guess(self, ctx):
        game = self.get_state(ctx.guild)
        if ctx.channel != game.channel and self.but.user != ctx.author:
            return
        guess = ctx.message.content.split('guess ',1)[1]

        if len(guess) == 1:
            if guess in game.wrong_list:
                await ctx.delete(delay=2)
                await ctx.send('Your dumb kid we already guessed that', delete_after=5)
            elif guess not in game.word.lower():
                game.missedLetters += 1
                game.guessList.append(guess)
                game.wrong_list.append(guess)
                await game.gameMsg.edit(embed=self.gameEmbed(ctx))
                await ctx.message.delete(delay=2)
                await ctx.send('Your dumb kid that letter isn\'t there', delete_after=5)
            else:
                game.guessList.append(guess)
                await game.gameMsg.edit(embed=self.gameEmbed(ctx))

        if not len(guess) == 1:
            if guess in game.wrong_list:
                await ctx.message.delete(delay=2)
                await ctx.send('Your dumb kid we already guessed that', delete_after=5)
            elif guess != game.word.lower():
                game.missedLetters += 1
                game.wrong_list.append(guess)
                await game.gameMsg.edit(embed=self.gameEmbed(ctx))
                await ctx.message.delete(delay=2)
                await ctx.send('Your dumb kid that word isn\'t there', delete_after=5)


    @hangman.command(name='destroy')
    @commands.guild_only()
    async def hangman_destroy(self, ctx):
        game = self.get_state(ctx.guild)
        game.running = 'false'
        game.missedLetters = 0
        game.gameMsg = ''
        game.guessList = []
        game.word = ''
        game.word_list = list(game.word)
        game.blanks = '_ '*len(game.word)
        game.blanks_list = list(game.blanks)
        game.wrong_list = []
        game.channel = ''
        await ctx.send('Hangman has been destroyed.')


class GuildState:

    def __init__(self):
        self.running = 'false'
        self.missedLetters = 0
        self.gameMsg = ''
        self.guessList = []
        self.word = ''
        self.word_list = list(self.word)
        self.blanks = '_ '*len(self.word)
        self.blanks_list = list(self.blanks)
        self.wrong_list = []
        self.channel = ''

def setup(bot):
    bot.add_cog(Hangman(bot))
