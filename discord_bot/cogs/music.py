import discord
from discord.ext import commands
import yt_dlp
import asyncio

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
        # Options pour le téléchargement YouTube (Qualité audio, pas de vidéo)
        self.ytdl_format_options = {
            'format': 'bestaudio/best',
            'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
            'restrictfilenames': True,
            'noplaylist': True,
            'nocheckcertificate': True,
            'ignoreerrors': False,
            'logtostderr': False,
            'quiet': True,
            'no_warnings': True,
            'default_search': 'auto',
            'source_address': '0.0.0.0'
        }
        
        # Options pour FFmpeg (Pour éviter que la musique coupe)
        self.ffmpeg_options = {
            'options': '-vn',
            'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5'
        }
        
        self.ytdl = yt_dlp.YoutubeDL(self.ytdl_format_options)

    # --- REJOINDRE LE VOCAL ---
    @commands.command(name="join")
    async def join(self, ctx):
        if not ctx.author.voice:
            return await ctx.send("Vas en voc d'abord connard")
        
        channel = ctx.author.voice.channel
        
        # Si le bot est déjà connecté ailleurs, on le déplace
        if ctx.voice_client:
            await ctx.voice_client.move_to(channel)
        else:
            await channel.connect()
            
        await ctx.send(f"Connecté à **{channel.name}** ")

    # --- QUITTER ---
    @commands.command(name="leave", aliases=["disconnect", "stop"])
    async def leave(self, ctx):
        if ctx.voice_client:
            await ctx.voice_client.disconnect()
            await ctx.send("J'ai quitté le salon vocal.")
        else:
            await ctx.send("Je ne suis pas connecté")

    # --- JOUER DE LA MUSIQUE ---
    @commands.command(name="play", aliases=["p"])
    async def play(self, ctx, *, query):
        """
        Joue une musique depuis YouTube.
        """
        # 1. Connexion au vocal si nécessaire
        if not ctx.voice_client:
            if ctx.author.voice:
                await ctx.author.voice.channel.connect()
            else:
                return await ctx.send("Vas en voc d'abord connard")

        # 2. On prévient que ça cherche
        msg = await ctx.send(f"Recherche de : **{query}**...")

        # 3. Si une musique joue déjà, on l'arrête
        if ctx.voice_client.is_playing():
            ctx.voice_client.stop()

        # 4. Recherche et Lecture
        try:
            # On lance la recherche (en mode bloquant pour pas faire bugger le bot)
            loop = asyncio.get_event_loop()
            data = await loop.run_in_executor(None, lambda: self.ytdl.extract_info(f"ytsearch:{query}", download=False))

            # Si c'est une recherche, on prend le premier résultat
            if 'entries' in data:
                data = data['entries'][0]
            
            url = data['url']
            title = data['title']
            
            # On lance la lecture avec FFmpeg
            # IMPORTANT : executable="ffmpeg" suppose que ffmpeg.exe est dans le dossier ou le PATH
            ctx.voice_client.play(discord.FFmpegPCMAudio(url, **self.ffmpeg_options, executable="ffmpeg"))
            
            await msg.edit(content=f"En cours de lecture : **{title}**")

        except Exception as e:
            print(e)
            await msg.edit(content=f"Erreur lors de la lecture")

    # --- PAUSE / RESUME ---
    @commands.command(name="pause")
    async def pause(self, ctx):
        if ctx.voice_client.is_playing():
            ctx.voice_client.pause()
            await ctx.send("Musique en pause.")

    @commands.command(name="resume")
    async def resume(self, ctx):
        if ctx.voice_client.is_paused():
            ctx.voice_client.resume()
            await ctx.send("Reprise de la musique.")

async def setup(bot):
    await bot.add_cog(Music(bot))