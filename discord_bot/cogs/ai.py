import discord
from discord.ext import commands
from google import genai
from google.genai import types
import json
import os

class AI(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
        with open('config.json') as f:
            self.config = json.load(f)
            
        self.client = genai.Client(api_key=self.config['gemini_key'])
        self.model_id = "gemini-2.5-flash-lite"
        
        if 'memory' not in self.bot.db:
            self.bot.db['memory'] = {}
            self.save_db()

        self.sessions = {}

    def save_db(self):
        with open('db.json', 'w') as f:
            json.dump(self.bot.db, f, indent=4)

    def get_user_memory(self, user_id):
        return self.bot.db['memory'].get(str(user_id), "Rien de spécial.")

    def get_user_session(self, user_id, username):
        """Crée une session avec la mémoire de l'utilisateur qui parle."""
        user_id = str(user_id)
        user_facts = self.get_user_memory(user_id)
        
        system_instruction = (
            f"Tu es un membre à part entière de ce serveur Discord. "
            f"Tu es cool, amical et tu tutoies. "
            f"Tu parles à {username}. "
            f"INFO SUR L'INTERLOCUTEUR : [{user_facts}]. "
            f"Si on te demande des infos sur un autre membre, utilise le contexte fourni à la fin du message."
            f"Tu es un ami virtuel cool sur un serveur Discord. "
            f"Tu parles de manière décontractée, tu tutoies. "
            f"Tu n'es PAS un assistant robotique formel. "
            f"Tu parle un langage (de rue) un peu plus soft"
            f"Tu parles actuellement à l'utilisateur : {username}. "
            f"VOICI CE QUE TU SAIS DÉJÀ SUR LUI (MÉMOIRE) : [{user_facts}]. "
            f"Utilise ces informations pour rendre la conversation amicale et personnelle."
            f"Parle toujours sans utiliser des emojis"
            f"Tu as le droit d'utiliser des insultes plus soft, tu peux pas exemple dire a quelqu'un que c'est un teubé ou un trou du cul(tdc) si il dis un truc tres con"
            f"Si quelqu'un te demande d'ou est ce que tu sais tant de choses sur lui et d'ou tu sors les informations sur lui, tu lui dis que tu as analysé les discussions sur le serveur et que tout vient de la"
        )

        if user_id not in self.sessions:
            self.sessions[user_id] = self.client.chats.create(
                model=self.model_id,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.8
                )
            )
        return self.sessions[user_id]

    # --- C'EST ICI QUE LA MAGIE OPÈRE ---
    async def generate_response(self, ctx, prompt):
        user_id = str(ctx.author.id)
        chat = self.get_user_session(user_id, ctx.author.name)

        # 1. On vérifie s'il y a des mentions d'autres personnes dans le message
        mentioned_context = ""
        if ctx.message.mentions:
            infos = []
            for member in ctx.message.mentions:
                # On ignore le bot lui-même et celui qui pose la question (déjà connu)
                if member.id != self.bot.user.id and member.id != ctx.author.id:
                    # On va chercher la mémoire de cette personne
                    mem = self.get_user_memory(member.id)
                    infos.append(f"Info sur {member.name} : {mem}")
            
            if infos:
                mentioned_context = "\n[CONTEXTE SUPPLÉMENTAIRE SUR LES AMIS MENTIONNÉS : " + " | ".join(infos) + "]"

        # 2. On colle ce contexte "secret" à la fin du message envoyé à Google
        final_prompt = prompt + mentioned_context

        async with ctx.channel.typing():
            try:
                response = chat.send_message(final_prompt)
                text_response = response.text

                if len(text_response) > 2000:
                    for i in range(0, len(text_response), 1900):
                        await ctx.send(text_response[i:i+1900])
                else:
                    await ctx.send(text_response)

            except Exception as e:
                print(f"Erreur AI: {e}")
                await ctx.send("Erreur API")

    # --- COMMANDES DE MÉMOIRE ---
    @commands.command(name="remember", aliases=["souviens", "note"])
    async def add_memory(self, ctx, *, info):
        """Ajoute une info sur toi."""
        user_id = str(ctx.author.id)
        current = self.bot.db['memory'].get(user_id, "")
        self.bot.db['memory'][user_id] = current + f" | {info}"
        self.save_db()
        
        # Reset de session pour prendre en compte le changement
        if user_id in self.sessions: del self.sessions[user_id]
        await ctx.send(f"Carré je m'en souviendrai")

    # ADMIN : Ajouter une info sur QUELQU'UN D'AUTRE (Pratique pour troller ou aider)
    @commands.command(name="setnote")
    @commands.has_permissions(manage_messages=True)
    async def set_note(self, ctx, member: discord.Member, *, info):
        """Force une note sur un autre membre."""
        user_id = str(member.id)
        current = self.bot.db['memory'].get(user_id, "")
        self.bot.db['memory'][user_id] = current + f" | {info}"
        self.save_db()
        await ctx.send(f"Ok j'ajoute ca sur {member.name}.")

    @commands.command(name="forget")
    async def forget_memory(self, ctx):
        user_id = str(ctx.author.id)
        if user_id in self.bot.db['memory']: del self.bot.db['memory'][user_id]
        if user_id in self.sessions: del self.sessions[user_id]
        self.save_db()
        await ctx.send("Memoire effacé")

    # --- INTERACTIVITÉ ---
    @commands.command(name="ask", aliases=["gemini"])
    async def ask_gemini(self, ctx, *, question):
        await self.generate_response(ctx, question)

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot: return

        is_mentioned = self.bot.user in message.mentions
        is_reply = False
        if message.reference:
            try:
                original = await message.channel.fetch_message(message.reference.message_id)
                if original.author == self.bot.user: is_reply = True
            except: pass

        if is_mentioned or is_reply:
            prompt = message.content.replace(f"<@{self.bot.user.id}>", "").strip() or "Salut !"
            ctx = await self.bot.get_context(message)
            await self.generate_response(ctx, prompt)

async def setup(bot):
    await bot.add_cog(AI(bot))