from discord.ext import commands
from discord import utils
import os
import lavalink
from discord import Embed
import discord
import re

url_rx = re.compile(r'https?://(?:www\.)?.+')

class MusicCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.music = lavalink.Client(self.bot.user.id)
        self.bot.music.add_node('localhost', 7778, 'Cucumber!Pass', 'na', 'music-node')
        self.bot.add_listener(self.bot.music.voice_update_handler, 'on_socket_response')
        self.bot.music.add_event_hook(self.trace_hook)
        self.shuffled = False


    @commands.command(name='join')
    async def join(self, ctx):
        member = utils.find(lambda m: m.id == ctx.author.id, ctx.guild.members)
        if member is not None and member.voice is not None:
            # User has to be in a channel to connect
            vc = member.voice.channel
            player = self.bot.music.player_manager.create(ctx.guild.id, endpoint=str(ctx.guild.region))
            # We cant connect if we are already connected
            if player.is_connected:
                return await ctx.channel.send('I am already connected to a Voice Channel')
            player.store('channel', ctx.channel.id)
            await self.connect_to(ctx.guild.id, str(vc.id))

    @commands.command(name='play')
    async def play(self, ctx, *, query: str):
        try:
            player = self.bot.music.player_manager.get(ctx.guild.id)
            # We can't play music if not connected
            if not player.is_connected:
                # So let's connect
                await self.join(ctx)

            if not url_rx.match(query):
                query = f'ytsearch:{query}'

            # Get 10 tracks from the search
            results = await player.node.get_tracks(query)
            embed = discord.Embed(color=discord.Color.blurple())
            # If playlist load songs, else YTsearch
            if results['loadType'] == 'PLAYLIST_LOADED':
                tracks = results['tracks']

                for track in tracks:
                    player.add(requester=ctx.author.id, track=track)

                embed.title = 'Playlist Queued!'
                embed.description = f'{results["playlistInfo"]["name"]} - {len(tracks)} tracks'
            elif results['loadType'] == 'TRACK_LOADED':
                tracks = results['tracks']

                for track in tracks:
                    player.add(requester=ctx.author.id, track=track)

                embed.title = 'Song Queued!'
                embed.description = f'[{track["info"]["title"]}]({track["info"]["uri"]})'
            else:
                tracks = results['tracks'][0:10]
                print(tracks)
                i = 0
                query_result = ''
                # Put tracks in a string and output as an Embed to the server
                for track in tracks:
                    i = i + 1
                    query_result = query_result + f'{i}) {track["info"]["title"]} - {track["info"]["uri"]}\n'
                embed.title = 'Pick a song'
                embed.description = query_result

                await ctx.send(embed=embed)

                # Check if message author is same as song requester
                def check(m):
                    return m.author.id == ctx.author.id
                # Grab requested song
                response = await self.bot.wait_for('message', check=check)
                track = tracks[int(response.content)-1]

                # Play requested song
                player.add(requester=ctx.author.id, track=track)

                # Show now playin or queued track
                if player.is_playing:
                    embed.title = 'Queued'
                    embed.description = f'[{track["info"]["title"]}]({track["info"]["uri"]})'
                if not player.is_playing:
                    embed = Embed()
                    embed.title = 'Now Playing'
                    embed.description = f'[{track["info"]["title"]}]({track["info"]["uri"]})'
            message = await ctx.send(embed=embed)
            await self._add_reaction_controls(message)

            if not player.is_playing:
                await player.play()


        except Exception as error:
            print(error)

    @commands.command(aliases=['np'])
    async def nowPlaying(self, ctx):
        player = self.bot.music.player_manager.get(ctx.guild.id)

        if player.is_playing:
            track = player.current
            embed = Embed()
            embed.title = 'Now Playing'
            embed.description = f'[{track.title}]({lavalink.format_time(player.position)})'
            message = await ctx.channel.send(embed=embed)
            await self._add_reaction_controls(message)

    @commands.command(aliases=['q'])
    async def queue(self, ctx):
        player = self.bot.music.player_manager.get(ctx.guild.id)
        embedQueue = Embed()
        embedQueue.title = 'Currnetly Playing'
        embedQueue.description = f'[{player.current.title}] ({lavalink.format_time(player.position)})'
        embedQueue.add_field(name="Next up", value=f'{self._extractTitle(ctx)}')
        message = await ctx.channel.send(embed=embedQueue)
        await self._add_reaction_controls(message)

    def _extractTitle(self, ctx):
        player = self.bot.music.player_manager.get(ctx.guild.id)
        queue = player.queue[0:10]
        i = 0
        queueTitles = ""
        for title in queue:
            i = i + 1
            if title.title:
                queueTitles = queueTitles + f'{i} {title.title}\n'
        return queueTitles

    @commands.command()
    async def skip(self, ctx, *n):
        player = self.bot.music.player_manager.get(ctx.guild.id)
        if player.is_playing and player.is_connected:
            if n:
                for x in range(int(n[0]) + 1):
                    await player.skip()
                await ctx.send(f'⏭| Skipped {n[0]} songs')
                return

            await ctx.send(f'⏭| Skipped {player.current.title}')
            await player.skip()

    @commands.command(aliases=['resume'])
    async def pause(self, ctx):
        player = self.bot.music.player_manager.get(ctx.guild.id)

        if not player.is_playing:
            return await ctx.send('Not playing.')

        if player.paused:
            await player.set_pause(False)
            await ctx.send('⏯ | Resumed')
        else:
            await player.set_pause(True)
            await ctx.send(' ⏯ | Paused')


    @commands.command()
    async def shuffle(self, ctx):
        player = self.bot.music.player_manager.get(ctx.guild.id)

        if not player.is_playing:
            return await ctx.send('Nothing playing.')

        player.shuffle = not player.shuffle

        await ctx.send('🔀 | Shuffle ' + ('enabled' if player.shuffle else 'disabled'))

    @commands.command(aliases=['loop'])
    async def repeat(self, ctx):
        #player = self.bot.music.player_manager.get(ctx.guild.id)

        #if not player.is_playing:
            #return await ctx.send('Nothing playing.')

        #player.repeat = not player.repeat

        await ctx.send('🔁 | Repeat does not work yet')


    @commands.command(aliases=['dc'])
    async def disconnect(self, ctx):
        #Disconnects the player from the voice channel and clears its queue.
        player = self.bot.music.player_manager.get(ctx.guild.id)

        if not player.is_connected:
            # We can't disconnect, if we're not connected.
            return await ctx.send('Not connected.')

        if not ctx.author.voice or (player.is_connected and ctx.author.voice.channel.id != int(player.channel_id)):
            # Abuse prevention. Users not in voice channels, or not in the same voice channel as the bot
            # may not disconnect the bot.
            return await ctx.send('You\'re not in my voicechannel!')

        # Clear the queue to ensure old tracks don't start playing
        # when someone else queues something.
        player.queue.clear()
        # Stop the current track so Lavalink consumes less resources.
        await player.stop()
        # Disconnect from the voice channel.
        await self.connect_to(ctx.guild.id, None)
        await ctx.send('*⃣ | Disconnected.')

    @commands.Cog.listener()
    async def on_reaction_add(self, reaction, user):
        player = self.bot.music.player_manager.get(reaction.message.guild.id)
        message = reaction.message
        if user != self.bot.user:
            await message.remove_reaction(reaction, user)
            if not user.voice or (player.is_connected and user.voice.channel.id != int(player.channel_id)):
                # Abuse prevention. Users not in voice channels, or not in the same voice channel as the bot
                # may not interact with the bot.
                return await ctx.send('You\'re not in my voicechannel!')
            if reaction.emoji == "⏮":
                await reaction.message.channel.send("Still working on that one.")
            if reaction.emoji == "⏯":
                await self.pause(reaction.message.channel)
            if reaction.emoji == "⏭":
                await self.skip(reaction.message.channel)
            if reaction.emoji == "🔀":
                await self.shuffle(reaction.message.channel)


    async def _add_reaction_controls(self, message):
        #Adds a 'control-panel' of reactions to a message that can be used to control the bot.
        CONTROLS = ["⏮", "⏯", "⏭", "🔀"]
        for control in CONTROLS:
            await message.add_reaction(control)

    async def trace_hook(self, event):
        # End of queue so let's get out of here
        if isinstance(event, lavalink.events.QueueEndEvent):
            guild_id = int(event.player.guild_id)
            await self.connect_to(guild_id, None)

    async def connect_to(self, guild_id: int, channel_id: str):
        ws = self.bot._connection._get_websocket(guild_id)
        await ws.voice_state(str(guild_id), channel_id)

def setup(bot):
    bot.add_cog(MusicCog(bot))
