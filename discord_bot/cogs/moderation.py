import discord
from discord.ext import commands
import datetime
import json

# Fonction utilitaire pour lire le temps (ex: 10m, 1h)
def convert_time(time_str):
    unit = time_str[-1]
    if unit not in ['s', 'm', 'h', 'd']:
        return None
    time_val = int(time_str[:-1])
    if unit == 's': return datetime.timedelta(seconds=time_val)
    if unit == 'm': return datetime.timedelta(minutes=time_val)
    if unit == 'h': return datetime.timedelta(hours=time_val)
    if unit == 'd': return datetime.timedelta(days=time_val)
    return None

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # On charge la config pour avoir l'ID des logs
        with open('config.json') as f:
            self.config = json.load(f)

    # --- USER INFO ---
    @commands.command(name="userinfo")
    @commands.has_permissions(manage_guild=True)
    async def user_info(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        
        # Calcul du nombre de warns
        warn_count = len(self.bot.db['warns'].get(str(member.id), []))

        embed = discord.Embed(color=0xfdfefe)
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="Membre", value=member.mention)
        embed.add_field(name="ID", value=member.id)
        embed.add_field(name="Créé le", value=member.created_at.strftime("%d/%m/%Y %H:%M"))
        embed.add_field(name="Rejoint le", value=member.joined_at.strftime("%d/%m/%Y %H:%M"))
        embed.add_field(name="Warns", value=str(warn_count))
        
        await ctx.send(embed=embed)

    """# --- BAN ---
    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, member: discord.Member, *, reason="Aucune raison"):
        if member.id == ctx.guild.owner_id:
            return await ctx.send("Impossible de bannir le propriétaire.")
        
        await member.ban(reason=reason)
        await ctx.send(f"{member} a été banni !")
        
        # Log
        log_channel = ctx.guild.get_channel(self.config['logs'])
        if log_channel:
            await log_channel.send(f"🚫 **[BAN]** {member} par {ctx.author}. Raison: {reason}")

    # --- MUTE / TIMEOUT (Moderne) ---
    # Remplace ton tempmute.js
    @commands.command(name="tempmute", aliases=["mute"])
    @commands.has_permissions(moderate_members=True) # Nouvelle permission Discord pour le Timeout
    async def tempmute(self, ctx, member: discord.Member, duration_str: str, *, reason="Aucune raison"):
        duration = convert_time(duration_str)
        if not duration:
            return await ctx.send("Format de durée invalide. Utilisez 10m, 1h, etc.")

        # Application du Timeout natif
        await member.timeout(duration, reason=reason)
        await ctx.send(f"{member.mention} a été rendu muet pour {duration_str}.")

        # Log
        log_channel = ctx.guild.get_channel(self.config['logs'])
        if log_channel:
            await log_channel.send(f"🔇 **[MUTE]** {member} par {ctx.author}. Durée: {duration_str}")

    @commands.command()
    @commands.has_permissions(moderate_members=True)
    async def unmute(self, ctx, member: discord.Member):
        # Pour unmute, on met le timeout à None
        await member.timeout(None)
        await ctx.send(f"{member.mention} peut de nouveau parler.")

    # --- WARN SYSTEM ---
    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def warn(self, ctx, member: discord.Member, *, reason="Aucune raison"):
        str_id = str(member.id)
        if str_id not in self.bot.db['warns']:
            self.bot.db['warns'][str_id] = []
        
        warn_data = {
            "reason": reason,
            "mod": ctx.author.id,
            "date": datetime.datetime.now().timestamp()
        }
        
        # .insert(0, ...) remplace .unshift de JS
        self.bot.db['warns'][str_id].insert(0, warn_data)
        
        # Sauvegarde JSON
        with open('db.json', 'w') as f:
            json.dump(self.bot.db, f, indent=4)

        await ctx.send(f"{member.mention} a été averti pour : {reason}")"""

    # --- CLEAR / PURGE ---
    @commands.command(name="clear", aliases=["purge", "clean"])
    @commands.has_permissions(manage_messages=True)
    async def clear(self, ctx, amount: int):
        """
        Supprime un nombre spécifique de messages.
        Usage: !clear 10
        """
        # On vérifie que le nombre est raisonnable pour éviter les abus
        if amount < 1:
            return await ctx.send("Tu dois supprimer au moins 1 message.")
        
        # limit=amount + 1 signifie qu'on supprime les X messages + la commande !clear elle-même
        deleted = await ctx.channel.purge(limit=amount + 1)
        
        # Petit message de confirmation qui s'autodétruit après 3 secondes
        # (On retire 1 au total pour ne compter que les vrais messages, pas la commande)
        await ctx.send(f"**{len(deleted) - 1}** messages ont été supprimés ", delete_after=3)

        # --- SAY (Le bot répète) ---
    @commands.command(name="say")
    @commands.has_permissions(manage_messages=True)
    async def say(self, ctx, *, message):
        """
        Fait parler le bot.
        Usage: !say Bonjour tout le monde
        """
        # On supprime le message de la commande (!say ...) pour que ce soit invisible
        await ctx.message.delete()
        
        # Le bot envoie le message
        await ctx.send(message)

    # --- SAY EMBED (Le bot répète dans un cadre joli) ---
    @commands.command(name="sayembed")
    @commands.has_permissions(manage_messages=True)
    async def say_embed(self, ctx, *, content):
        """
        Fait parler le bot dans un Embed.
        Usage: !sayembed Ceci est une annonce importante !
        Astuce: Utilise | pour séparer le Titre du Message.
        Ex: !sayembed Annonce|Le serveur va fermer.
        """
        await ctx.message.delete()

        # Petite astuce : on vérifie s'il y a un séparateur "|"
        if "|" in content:
            title, description = content.split("|", 1)
            # On nettoie les espaces inutiles autour
            embed = discord.Embed(title=title.strip(), description=description.strip(), color=0xfdfefe)
        else:
            # Sinon, pas de titre, juste le texte
            embed = discord.Embed(description=content, color=0xfdfefe)

        # On peut mettre l'auteur du message en footer (optionnel, pour savoir qui a fait l'annonce)
        embed.set_footer(text=f"Annonce par {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
        
        await ctx.send(embed=embed)

        # --- DM (Message Privé) ---
    @commands.command(name="dm", aliases=["mp", "pmsg"])
    @commands.has_permissions(manage_messages=True)
    async def dm(self, ctx, member: discord.Member, *, message):
        """
        Envoie un message privé à un membre via le bot.
        Usage: !dm @User Ton message ici
        """
        # On supprime la commande de l'auteur pour la confidentialité
        await ctx.message.delete()

        try:
            # On essaie d'envoyer le message
            await member.send(message)
            
            # Confirmation pour l'admin (qui s'efface après 5s)
            await ctx.send(f"✅ Message envoyé à {member.mention}", delete_after=5)
            
        except discord.Forbidden:
            # Cette erreur arrive si le membre a fermé ses MP ou bloqué le bot
            await ctx.send(f"Impossible d'envoyer un MP à {member.mention}. Ses messages privés sont fermés.", delete_after=5)
        except Exception as e:
            # Autres erreurs imprévues
            await ctx.send(f"Une erreur est survenue : {e}", delete_after=5)

async def setup(bot):
    await bot.add_cog(Moderation(bot))