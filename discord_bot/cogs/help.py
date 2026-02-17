import discord
from discord.ext import commands

class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help")
    async def help(self, ctx):
        embed = discord.Embed(
            title="Aide du Bot",
            description=f"Préfixe du bot : `{ctx.prefix}`\nListe des commandes disponibles :",
            color=0xfdfefe # La couleur blanche de ton ancien bot
        )
        
        # --- Catégorie MODÉRATION ---
        # Tu peux ajouter des émojis pour faire joli
        modo_text = (
            #"`!ban @user [raison]` : Bannir un membre\n"
            #"`!tempmute @user [durée] [raison]` : Mute temporaire\n"
            #"`!unmute @user` : Rendre la parole\n"
            #"`!warn @user [raison]` : Avertir un membre\n"
            "`!userinfo @user` : Infos sur un membre\n"
            "`!clear [n]` : Supprime n message recents\n"
            "`!say` : Le bot repete ton message\n"
            "`!sayembed` : Le bon repete ton message embed\n"
            "`!dm @user [message]` : Envoi un mesage privé a @user\n"
        )
        embed.add_field(name="Modration", value=modo_text, inline=False)

        # --- Catégorie FUN ---
        fun_text = (
            "`!txtart [texte]` : Transforme texte en ASCII art"
        )
        embed.add_field(name="Fun", value=fun_text, inline=False)

        # --- Categorie Utilities---#
        utilities_text = (
            "`!pileouface` : Lance une pièce\n"
            "`!choix [option1] [option2]...` : Choisis une option pour toi\n"
            "`!sondage [question]` : Crée un sondage avec réactions ✅❌\n"
            "`!team` : Crée 2 équipes avec les participants du voc\n"
            "`!avatar @user` : Affiche la photo de profil en grand\n"
        )
        embed.add_field(name="Utilities", value=utilities_text, inline=False)

        # --- Categorie Intelligence artificielle---#
        ai_text = (
            "`!ask [question]` : Pose une question a gemini\n"
            "`!resetai` : Choisis une option pour toi\n"
    
        )
        embed.add_field(name="Intelligence Artificielle", value=ai_text, inline=False)

        # --- Categorie Hall of Goy---#
        quote_text = (
            "`!quote` : Affiche une citation aléatorie du serv\n"
            "`!quoteadd Sauvegarde la citation` : Sauvegarde la citation (en repondant)\n"
        )
        embed.add_field(name="Halle of Goy", value=quote_text, inline=False)

        # --- Categorie Games---#
        games_text = (
            "`!pfc [choix]` : Joue à Pierre Feuille Ciseaux\n"
            "`!roulette` Roulette russe chance sur 6\n"
        )
        embed.add_field(name="Jeux", value=games_text, inline=False)

        music_text = (
            "`!play [musique]` : Joue la musique\n"
            "`!stop` : Stop la musique\n"
            "`!pause` : Met pause la musique\n"
            "`!resume` : Reprise de la musique\n"
        )
        embed.add_field(name="Utilities", value=music_text, inline=False)

        # Pied de page
        embed.set_footer(text=f"Demandé par {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
        
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Help(bot))