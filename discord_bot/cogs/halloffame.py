import discord
from discord.ext import commands
import json
import random
import datetime

class HallOfFame(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # On s'assure que la section 'quotes' existe dans la DB au démarrage
        if 'quotes' not in self.bot.db:
            self.bot.db['quotes'] = []
            self.save_db()

    def save_db(self):
        """Fonction utilitaire pour sauvegarder le JSON"""
        with open('db.json', 'w') as f:
            json.dump(self.bot.db, f, indent=4)

    # --- COMMANDE PRINCIPALE !quote ---
    @commands.group(invoke_without_command=True)
    async def quote(self, ctx, quote_id: int = None):
        """
        Affiche une citation.
        Usage: !quote (Aléatoire) OU !quote 5 (ID spécifique)
        """
        quotes = self.bot.db.get('quotes', [])

        if not quotes:
            return await ctx.send("❌ Le Hall of Fame est vide ! Utilise `!quote add` pour ajouter quelque chose.")

        # Si aucun ID n'est donné, on prend au hasard
        if quote_id is None:
            selected_quote = random.choice(quotes)
        else:
            # On cherche la quote avec l'ID spécifique (index + 1)
            # On ajuste car les humains comptent à partir de 1, l'ordi à partir de 0
            if 1 <= quote_id <= len(quotes):
                selected_quote = quotes[quote_id - 1]
            else:
                return await ctx.send(f"❌ La citation #{quote_id} n'existe pas.")

        # Création de l'affichage (Embed)
        embed = discord.Embed(color=0xFFD700) # Couleur Or
        embed.title = f"🏆 Hall of Fame #{quotes.index(selected_quote) + 1}"
        embed.description = f"**« {selected_quote['text']} »**"
        
        # Si on a l'auteur de la phrase, on l'affiche
        if 'author' in selected_quote:
            embed.set_footer(text=f"– {selected_quote['author']} (Ajouté par {selected_quote['added_by']})")
        else:
             embed.set_footer(text=f"Ajouté par {selected_quote['added_by']}")

        # Si on a une date
        if 'date' in selected_quote:
            embed.timestamp = datetime.datetime.fromisoformat(selected_quote['date'])

        await ctx.send(embed=embed)

    # --- AJOUTER UNE CITATION ---
    @quote.command(name="add")
    async def add_quote(self, ctx, *, text=None):
        """
        Ajoute une citation.
        2 méthodes :
        1. !quote add "Phrase drôle"
        2. Répondre à un message avec "!quote add"
        """
        target_author = "Inconnu"
        content = text

        # Méthode "Réponse" (Le plus stylé)
        if ctx.message.reference:
            original_message = await ctx.channel.fetch_message(ctx.message.reference.message_id)
            content = original_message.content
            target_author = original_message.author.name
            # Si l'utilisateur a aussi écrit du texte, on l'ajoute comme contexte
            if text:
                content = f"{content} ({text})"
        
        # Méthode "Manuelle"
        elif text:
            content = text
            # On essaie de deviner si l'utilisateur a mis un format "Auteur : Phrase"
            if ":" in content:
                split_text = content.split(":", 1)
                target_author = split_text[0].strip()
                content = split_text[1].strip()
        else:
            return await ctx.send("❌ Tu dois écrire la citation ou répondre à un message ! Ex: `!quote add C'est pas faux`")

        # Création de l'objet citation
        new_quote = {
            "text": content,
            "author": target_author,
            "added_by": ctx.author.name,
            "date": datetime.datetime.now().isoformat()
        }

        self.bot.db['quotes'].append(new_quote)
        self.save_db()

        count = len(self.bot.db['quotes'])
        await ctx.send(f"✅ Citation ajoutée au Hall of Fame (ID: **#{count}**) !")

    # --- SUPPRIMER (Admin seulement) ---
    @quote.command(name="remove", aliases=["del", "delete"])
    @commands.has_permissions(manage_messages=True)
    async def remove_quote(self, ctx, quote_id: int):
        """Supprime une citation par son ID."""
        quotes = self.bot.db.get('quotes', [])
        
        if 1 <= quote_id <= len(quotes):
            removed = quotes.pop(quote_id - 1)
            self.save_db()
            await ctx.send(f"🗑️ La citation #{quote_id} (« {removed['text']} ») a été supprimée.")
        else:
            await ctx.send("❌ ID introuvable.")

async def setup(bot):
    await bot.add_cog(HallOfFame(bot))