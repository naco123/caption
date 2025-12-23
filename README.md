# 🤖 Caption Generator Bot

Bot Discord qui génère des captions virales pour Threads/Instagram optimisées pour l'audience américaine.

## Features

- 📝 Génération de captions contextuelles basées sur l'image
- 🎯 CTA optimisé pour engagement US
- 🔄 Mode batch (plusieurs variations)
- ⚡ Powered by Claude Sonnet 4 Vision
- 🚀 Déployé sur Railway

## Commandes

- `!caption` - Génère une caption pour une image
- `!batch [2-5]` - Génère plusieurs variations
- `!help` - Affiche l'aide
- `!ping` - Teste la latence
- `!stats` - Statistiques du bot

## Setup Local

1. Clone le repo
2. Install dependencies: `pip install -r requirements.txt`
3. Copie `.env.example` vers `.env`
4. Remplis les variables d'environnement
5. Lance: `python bot.py`

## Déploiement Railway

1. Push le code sur GitHub
2. Connecte Railway à ton repo
3. Ajoute les variables d'environnement:
   - `DISCORD_TOKEN` - Token du bot Discord
   - `ANTHROPIC_API_KEY` - Clé API Anthropic
4. Deploy!

## Utilisation

1. Upload une image sur Discord
2. Tape `!caption` dans le message
3. Le bot analyse l'image et génère une caption optimisée
4. Copie la caption et poste sur Threads!

## Variables d'environnement

- `DISCORD_TOKEN` - Token du bot Discord (depuis Discord Developer Portal)
- `ANTHROPIC_API_KEY` - Clé API Anthropic (depuis console.anthropic.com)

## Support

Pour toute question ou problème, contacte Big.
