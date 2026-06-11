# DNB-Moderation

## Lokaal draaien (ontwikkeling)

**Installatie**:
```bash
pip install -r requirements.txt
```

**Bot starten**:
```bash
python main.py
```

## 24/7 Online Hosting

### Option 1: Railway (aanbevolen, gratis credits)

1. Push je code naar GitHub
2. Ga naar [Railway.app](https://railway.app) en log in met GitHub
3. Maak een nieuw project → "Deploy from GitHub repo"
4. Selecteer je `DNB-Moderation` repository
5. Railway detecteert `requirements.txt` automatisch
6. Zet environment variabelen in Railway:
   - `DISCORD_TOKEN`
   - `DISCORD_CLIENT_ID`
   - `DISCORD_CLIENT_SECRET`
7. Bot draait 24/7!

### Option 2: Replit

1. Ga naar [Replit.com](https://replit.com) 
2. Klik "Create" → "Import from GitHub" → selecteer je repo
3. Zet `.env` variabelen in de Secrets tab
4. Klik "Run" om te starten
5. Voeg een Replit "Always On" subscription toe voor 24/7 uptime

### Option 3: Heroku (betaald, maar stabiel)

1. `heroku create your-bot-name`
2. `heroku config:set DISCORD_TOKEN=je_token`
3. `git push heroku main`
4. Bot draait op Heroku servers

### Option 4: Docker op VPS (volledig beheer)

- Huur een VPS (DigitalOcean, Linode, etc.)
- SSH in en clone je repo
- Draai `docker-compose up -d`
- Bot blijft online zolang de VPS aan staat

## Lokaal testen met Docker

**Docker (aanbevolen)**:

```bash
docker-compose up -d --build
docker-compose logs -f
```

**Eenvoudig restart-script**:

```bash
chmod +x run_forever.sh
./run_forever.sh
```

Logs worden opgeslagen in `bot_supervisor.log`.
