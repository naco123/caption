import discord
from discord.ext import commands
import anthropic
import os
import base64
import logging

# Configuration logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration depuis variables d'environnement
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

if not DISCORD_TOKEN or not ANTHROPIC_API_KEY:
    raise ValueError("DISCORD_TOKEN et ANTHROPIC_API_KEY doivent être définis dans les variables d'environnement")

# Setup bot Discord
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Client Anthropic
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# Prompt système pour génération de captions
CAPTION_SYSTEM_PROMPT = """Tu es un expert en création de captions Threads/Instagram virales pour audience américaine.

RÈGLES STRICTES:
1. Analyse l'image et identifie les éléments clés (personne, lieu, style, mood, objets)
2. Crée une caption courte (1-2 phrases max) qui:
   - Est en rapport DIRECT avec l'image
   - Utilise un ton casual, relatable, Gen Z/Millennial américain
   - Pose une question ouverte OU fait une affirmation controversée/intéressante
   - Incite fortement au commentaire

3. Le CTA (Call-To-Action) doit:
   - Être une QUESTION directe liée à l'image
   - Cibler spécifiquement l'audience US (références culturelles, slang, topics)
   - Être facile à répondre (pas de questions complexes)
   - Créer du débat ou de l'engagement émotionnel

EXEMPLES DE STYLE:

Image: Femme en uniforme militaire
Caption: "the army gives you discipline and prep before hittin' the force, for me it was a crucial step"

Image: Femme avec bière
Caption: "Men be honest... what do you think of women who drink beer?"

Image: Femme en robe dans Uber
Caption: "We're in an Uber with only 10 minutes before our arrival. What would be your 1st instinct? 😏"

Image: Hôtesse de l'air
Caption: "Who wants to flight with me?✈️"

Image: Goth girl
Caption: "I wish older men were into goth girls 🖤"

TONE: Casual, confident, slightly flirty/playful, relatable, American slang OK

FORMAT DE RÉPONSE (simple et clair):
Caption: [ta caption ici]
Style: [type de caption - Question/Statement/Invitation]
Target: [démographie cible]
Best Time: [meilleur moment pour poster en EST]
"""

@bot.event
async def on_ready():
    logger.info(f'{bot.user} est connecté et prêt!')
    logger.info(f'Bot actif sur {len(bot.guilds)} serveur(s)')
    
    # Status
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="!caption | !help"
        )
    )

@bot.event
async def on_command_error(ctx, error):
    """Gestion des erreurs"""
    if isinstance(error, commands.CommandNotFound):
        # Ignore silencieusement les commandes inconnues
        pass
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Argument manquant. Utilise `!help` pour plus d'infos.")
    else:
        logger.error(f"Erreur: {error}")
        await ctx.send(f"❌ Une erreur est survenue.")

@bot.command(name='caption')
async def generate_caption(ctx):
    """Génère une caption + CTA pour une image attachée"""
    
    # Vérifier qu'il y a une image
    if not ctx.message.attachments:
        embed = discord.Embed(
            title="❌ Image manquante",
            description="Merci d'attacher une image avec la commande !\n\n**Utilisation:**\n1. Upload une image\n2. Dans le message, tape `!caption`\n3. Envoie",
            color=discord.Color.red()
        )
        await ctx.send(embed=embed)
        return
    
    # Récupérer la première image
    attachment = ctx.message.attachments[0]
    
    # Vérifier que c'est bien une image
    if not attachment.content_type or not attachment.content_type.startswith('image'):
        await ctx.send("❌ Le fichier doit être une image (jpg, png, webp, gif)")
        return
    
    # Vérifier la taille (max 5MB)
    if attachment.size > 5 * 1024 * 1024:
        await ctx.send("❌ L'image est trop grande (max 5MB)")
        return
    
    # Message de chargement
    loading_msg = await ctx.send("🔄 Analyse de l'image en cours... ⏳")
    
    try:
        # Télécharger l'image
        image_data = await attachment.read()
        
        # Convertir en base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Déterminer le media_type
        media_type = attachment.content_type
        
        logger.info(f"Génération caption pour {ctx.author} - Image: {attachment.filename}")
        
        # Appel API Claude avec vision
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=CAPTION_SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_base64
                            }
                        },
                        {
                            "type": "text",
                            "text": "Analyse cette image et génère une caption virale style Threads/Instagram avec un CTA fort pour audience américaine. Sois créatif, contextuel, et utilise le format que je t'ai donné."
                        }
                    ]
                }
            ]
        )
        
        # Extraire la réponse
        response_text = message.content[0].text
        
        # Créer embed avec résultat
        embed = discord.Embed(
            title="✨ Caption générée avec succès!",
            description=response_text,
            color=discord.Color.purple()
        )
        embed.set_thumbnail(url=attachment.url)
        embed.set_footer(text=f"Demandé par {ctx.author.display_name} | Édite si besoin!", icon_url=ctx.author.avatar.url if ctx.author.avatar else None)
        embed.add_field(
            name="💡 Tip",
            value="Copie la caption et poste au timing recommandé pour max engagement!",
            inline=False
        )
        
        # Envoyer la réponse
        await loading_msg.delete()
        await ctx.send(embed=embed)
        
        logger.info(f"Caption générée avec succès pour {ctx.author}")
        
    except anthropic.APIError as e:
        await loading_msg.edit(content=f"❌ Erreur API Anthropic: {str(e)}")
        logger.error(f"Erreur API Anthropic: {e}")
    except Exception as e:
        await loading_msg.edit(content=f"❌ Erreur inattendue: {str(e)}")
        logger.error(f"Erreur inattendue: {e}", exc_info=True)

@bot.command(name='batch')
async def batch_caption(ctx, variations: int = 3):
    """Génère plusieurs variations de captions pour la même image"""
    
    if variations < 2 or variations > 5:
        await ctx.send("❌ Le nombre de variations doit être entre 2 et 5")
        return
    
    # Vérifier qu'il y a une image
    if not ctx.message.attachments:
        await ctx.send("❌ Merci d'attacher une image avec la commande !")
        return
    
    attachment = ctx.message.attachments[0]
    
    if not attachment.content_type or not attachment.content_type.startswith('image'):
        await ctx.send("❌ Le fichier doit être une image")
        return
    
    loading_msg = await ctx.send(f"🔄 Génération de {variations} variations... ⏳")
    
    try:
        image_data = await attachment.read()
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        media_type = attachment.content_type
        
        # Génération avec prompt modifié
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            system=CAPTION_SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_base64
                            }
                        },
                        {
                            "type": "text",
                            "text": f"Génère {variations} variations DIFFÉRENTES de captions pour cette image. Varie les styles (question, statement, invitation, etc.) et les angles d'approche. Numérote-les clairement (1., 2., 3., etc.)"
                        }
                    ]
                }
            ]
        )
        
        response_text = message.content[0].text
        
        embed = discord.Embed(
            title=f"✨ {variations} Variations générées!",
            description=response_text,
            color=discord.Color.gold()
        )
        embed.set_thumbnail(url=attachment.url)
        embed.set_footer(text=f"Demandé par {ctx.author.display_name} | Choisis ta préférée!", icon_url=ctx.author.avatar.url if ctx.author.avatar else None)
        
        await loading_msg.delete()
        await ctx.send(embed=embed)
        
        logger.info(f"Batch de {variations} captions généré pour {ctx.author}")
        
    except Exception as e:
        await loading_msg.edit(content=f"❌ Erreur: {str(e)}")
        logger.error(f"Erreur batch: {e}", exc_info=True)

@bot.command(name='help')
async def help_command(ctx):
    """Affiche l'aide complète du bot"""
    
    embed = discord.Embed(
        title="📖 Guide Caption Generator Bot",
        description="Bot AI qui génère des captions virales pour Threads/Instagram optimisées pour l'audience US 🇺🇸",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="📝 !caption",
        value="Génère une caption + CTA pour ton image\n*Usage: Upload image + `!caption`*",
        inline=False
    )
    
    embed.add_field(
        name="🔄 !batch [2-5]",
        value="Génère plusieurs variations de captions\n*Usage: Upload image + `!batch 3`*",
        inline=False
    )
    
    embed.add_field(
        name="❓ !help",
        value="Affiche ce message d'aide",
        inline=False
    )
    
    embed.add_field(
        name="💡 Comment utiliser",
        value="1️⃣ Upload une photo sur Discord\n2️⃣ Tape `!caption` dans le message\n3️⃣ Envoie et attends la génération\n4️⃣ Copie la caption et poste sur Threads!",
        inline=False
    )
    
    embed.add_field(
        name="✨ Features",
        value="✅ Analyse contextuelle de l'image\n✅ CTA optimisé pour engagement US\n✅ Ton Gen Z/Millennial\n✅ Timing recommandé\n✅ Multiple variations disponibles",
        inline=False
    )
    
    embed.set_footer(text="Créé par Big | Propulsé par Claude Sonnet 4")
    
    await ctx.send(embed=embed)

@bot.command(name='ping')
async def ping(ctx):
    """Teste la latence du bot"""
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! Latence: {latency}ms")

@bot.command(name='stats')
async def stats(ctx):
    """Affiche les statistiques du bot"""
    
    embed = discord.Embed(
        title="📊 Statistiques du Bot",
        color=discord.Color.green()
    )
    
    embed.add_field(name="Serveurs", value=len(bot.guilds), inline=True)
    embed.add_field(name="Utilisateurs", value=sum(g.member_count for g in bot.guilds), inline=True)
    embed.add_field(name="Latence", value=f"{round(bot.latency * 1000)}ms", inline=True)
    
    await ctx.send(embed=embed)

# Lancer le bot
if __name__ == "__main__":
    logger.info("Démarrage du bot...")
    bot.run(DISCORD_TOKEN)
