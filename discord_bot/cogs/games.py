import discord
from discord.ext import commands
import random

class Games(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # --- PIERRE FEUILLE CISEAUX ---
    @commands.command(name="pfc")
    async def pfc(self, ctx, choice: str):
        """Joue à Pierre Feuille Ciseaux."""
        options = ["pierre", "feuille", "ciseaux"]
        user_choice = choice.lower()

        if user_choice not in options:
            return await ctx.send("Choisis entre : pierre, feuille ou ciseaux.")

        bot_choice = random.choice(options)
        
        # Logique de victoire
        result = "Personne a gagné bleeeeeeh"
        if user_choice == bot_choice:
            result = "Égalité"
        elif (user_choice == "pierre" and bot_choice == "ciseaux") or \
             (user_choice == "feuille" and bot_choice == "pierre") or \
             (user_choice == "ciseaux" and bot_choice == "feuille"):
            result = "lahister il a gagné ?"
        else:
            result = "T'es sah la salope ? Tu perds contre un bot ?"

        await ctx.send(f"Toi : **{user_choice}** vs Moi : **{bot_choice}**\n {result}")

async def setup(bot):
    await bot.add_cog(Games(bot))