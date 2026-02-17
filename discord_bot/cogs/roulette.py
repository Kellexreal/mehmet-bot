import discord
from discord.ext import commands
import random
import asyncio
import datetime

class Roulette(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="roulette", aliases=["rr"])
    async def russian_roulette(self, ctx):
        """
        Joue à la Roulette Russe.
        1 chance sur 6 d'être muet pendant 1 minute.
        """
        await ctx.send(f" {ctx.author.mention} met une balle dans le barillet et le fait tourner")
        await asyncio.sleep(2) # Suspense

        # 1 chance sur 6 (le chiffre 1 est la balle)
        bullet = random.randint(1, 6)

        if bullet == 1:
            try:
                # Exclusion de 60 secondes (Time out)
                duration = datetime.timedelta(seconds=60)
                await ctx.author.timeout(duration, reason="Il a perdu a la roulette cette ptite merde")
                
                await ctx.send(f"Mdrrr {ctx.author.mention} est mort (mute 60s).")
            
            except discord.Forbidden:
                await ctx.send(f"T'es un admin je peux pas te tuer, maitre")
        else:
            await ctx.send(f" **T'as eu de la chance porte tes couilles et réessaye**")

async def setup(bot):
    await bot.add_cog(Roulette(bot))