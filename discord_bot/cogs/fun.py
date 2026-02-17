import discord
from discord.ext import commands
import pyfiglet

class Fun(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="txtart")
    async def txtart(self, ctx, *, content):
        if len(content) > 20:
            return await ctx.send("Texte trop long !")
            
        # Conversion ASCII
        ascii_art = pyfiglet.figlet_format(content)
        
        embed = discord.Embed(color=0xfdfefe)
        embed.description = f"```\n{ascii_art}\n```"
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Fun(bot))