import discord
from discord.ext import commands
import random
import asyncio

class Utilities(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # --- 1. PILE OU FACE ---
    @commands.command(name="pileouface", aliases=["pf", "coin", "flip"])
    async def coin_flip(self, ctx):
        """Lance une pièce."""
        result = random.choice(["🌕 **PILE**", "🌑 **FACE**"])
        
        # Petit effet de suspense
        msg = await ctx.send("La pièce tourne...")
        await asyncio.sleep(1) # Pause de 1 seconde
        await msg.edit(content=f"C'est tombé sur : {result} !")

    # --- 2. LE CHOIX (DÉCIDEUR) ---
    @commands.command(name="choix", aliases=["choose", "pick"])
    async def choose(self, ctx, *options):
        """
        Le bot choisit pour vous.
        """
        if len(options) < 2:
            return await ctx.send("Donne au moins deux choix tdc t'es con ou quoi ?")
        
        choice = random.choice(options)
        
        embed = discord.Embed(color=0x9b59b6, description=f"Je choisis : **{choice}**")
        await ctx.send(embed=embed)

    # --- 3. SONDAGE RAPIDE ---
    @commands.command(name="sondage", aliases=["poll"])
    async def poll(self, ctx, *, question):
        """
        Crée un sondage Oui/Non.
        Usage: !sondage On mange au resto ce soir ?
        """
        # On supprime le message original pour que ce soit propre
        await ctx.message.delete()
        
        embed = discord.Embed(title="Sondage", description=question, color=0x3498db)
        embed.set_author(name=ctx.author.display_name, icon_url=ctx.author.display_avatar.url)
        embed.set_footer(text="Réagissez ci-dessous !")
        
        msg = await ctx.send(embed=embed)
        
        # Le bot ajoute les réactions automatiquement
        await msg.add_reaction("✅")
        await msg.add_reaction("❌")

    # --- 4. CRÉATEUR D'ÉQUIPES (Vocal) ---
    @commands.command(name="team", aliases=["teams"])
    async def team(self, ctx):
        """
        Crée 2 équipes aléatoires avec les gens du vocal.
        Usage: Connectez-vous en vocal et tapez !team
        """
        # Vérifie si l'auteur est dans un salon vocal
        if not ctx.author.voice:
            return await ctx.send("Connecte toi au voc avant sah t'es vraiment con")
        
        # Récupère les membres du salon (en ignorant les bots)
        members = [m for m in ctx.author.voice.channel.members if not m.bot]
        
        if len(members) < 2:
            return await ctx.send("❌Tu veux créer 2 teams avec un seul joueur ? Nn toi t'es vraiment pas normal faut consulter")

        # Mélange les joueurs
        random.shuffle(members)
        
        # Divise la liste en deux
        mid_point = len(members) // 2
        team_1 = members[:mid_point]
        team_2 = members[mid_point:]
        
        # Création de l'affichage
        embed = discord.Embed(title="Équipes Générées", color=0xe74c3c)
        
        # Mise en forme des listes (tirets)
        t1_list = "\n".join([f"• {m.mention}" for m in team_1])
        t2_list = "\n".join([f"• {m.mention}" for m in team_2])
        
        embed.add_field(name="🔴 Équipe Rouge", value=t1_list, inline=True)
        embed.add_field(name="🔵 Équipe Bleue", value=t2_list, inline=True)
        
        await ctx.send(embed=embed)

    # --- 5. PHOTO DE PROFIL (AVATAR) ---
    @commands.command(name="avatar", aliases=["pp"])
    async def avatar(self, ctx, member: discord.Member = None):
        """Affiche la photo de profil en grand."""
        member = member or ctx.author
        
        embed = discord.Embed(title=f"Avatar de {member.name}", color=0xfdfefe)
        embed.set_image(url=member.display_avatar.url)
        
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Utilities(bot))