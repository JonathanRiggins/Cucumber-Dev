import discord
import json
import os
from discord.ext import commands
from discord import User

class Level(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member):
        #When member joins server update json file with default level
        with open('users.json', 'r') as f:
            users = json.load(f)

        await self.update_data(users, member)

        with open('users.json', 'w') as f:
            json.dump(users, f)

    @commands.Cog.listener()
    @commands.cooldown(1, 30, commands.BucketType.user)
    async def on_message(self, message):
        if message.author == self.bot.user:
            return
        #When member messages give exp and check for level up
        with open('users.json', 'r') as f:
            users = json.load(f)

            await self.update_data(users, message.author)
            await self.add_experience(users, message.author, 5)
            await self.level_up(users, message.author, message)

            with open('users.json', 'w') as f:
                json.dump(users, f)

    async def update_data(self, users, user):
        #Assign default level and exp
        if not f'{user.id}' in users:
            users[f'{user.id}'] = {}
            users[f'{user.id}']['experience'] = 0
            users[f'{user.id}']['level'] = 1

    async def add_experience(self, users, user, exp):
        #Give exp
        users[f'{user.id}']['experience'] += exp

    async def level_up(self, users, user, message):
        #Congratulate user on level up
        experience = users[f'{user.id}']['experience']
        lvl_start = users[f'{user.id}']['level']
        lvl_end = int(experience ** (1/4))

        if lvl_start < lvl_end :
            await message.channel.send('{} is {} times as nutritious as a Cucumber'.format(user.mention, lvl_end))
            users[f'{user.id}']['level'] = lvl_end

    @commands.command(aliases=['level'])
    @commands.guild_only()
    async def stats(self, ctx):
        #Print stats for specified user to chat
        user = ctx.message.author
        if '@' in ctx.message.content:
            if len(ctx.message.mentions) > 1:
                await ctx.send('{} be patient little one. I can only take one at a time'.format(user.mention))
                return
            else:
                user = ctx.message.mentions[0]
                await self._stats(ctx, user)
        else:
            await self._stats(ctx, user)

    async def _stats(self, ctx, user):
        #Handles json file for stats command
        with open('users.json', 'r') as f:
            users = json.load(f)

        experience = users[f'{user.id}']['experience']
        lvl = users[f'{user.id}']['level']

        embed = discord.Embed(
            title='Cucumber Stats', description='{} is {} times as nutritious as a Cucumber with {} Nutrient Points'.format(user.mention, lvl, experience)
            )
        embed.set_footer(
            text=f"Stats for {user}",
            icon_url=user.avatar_url
            )

        await ctx.send("", embed=embed)



def setup(bot):
    bot.add_cog(Level(bot))
