# 🎮 Roblox Outfit Fetcher Discord Bot

A Discord bot that fetches outfit information from Roblox, similar to Bloxiana's `/cac` command.

## Features

- `/outfit <id>` - Get details of any Roblox outfit by ID
- `/avatar <username>` - View any player's current avatar with all asset IDs
- `/outfits <username>` - List a player's saved outfits

## Quick Setup Guide

### Step 1: Create a Discord Application

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **"New Application"**
3. Give your bot a name (e.g., "Outfit Fetcher")
4. Go to the **"Bot"** section in the left sidebar
5. Click **"Add Bot"**
6. Under the bot's username, click **"Reset Token"** and copy the token
   - ⚠️ **Keep this token secret!** Never share it publicly.

### Step 2: Set Bot Permissions

1. In the **"Bot"** section:
   - Enable **"MESSAGE CONTENT INTENT"** (scroll down to find it)
2. Go to **"OAuth2" → "URL Generator"**
3. Select scopes: `bot` and `applications.commands`
4. Select permissions:
   - Send Messages
   - Embed Links
   - Attach Files
   - Use Slash Commands
5. Copy the generated URL and open it to invite the bot to your server

### Step 3: Install Python Dependencies

Make sure you have Python 3.8+ installed, then run:

```bash
pip install -r requirements.txt
```

### Step 4: Run the Bot

**Option A: Environment Variable (Recommended)**
```bash
# Linux/Mac
export DISCORD_BOT_TOKEN='your_token_here'
python bot.py

# Windows (Command Prompt)
set DISCORD_BOT_TOKEN=your_token_here
python bot.py

# Windows (PowerShell)
$env:DISCORD_BOT_TOKEN='your_token_here'
python bot.py
```

**Option B: Direct in Code (Not recommended for production)**
Replace the token line in `bot.py`:
```python
token = "your_token_here"  # Replace this with your actual token
```

---

## Commands

### `/outfit <outfit_id>`
Fetches detailed information about a Roblox outfit.

**Example:** `/outfit 5144650118`

**Shows:**
- Face/Hair Accessories
- Hats
- Shirts/Pants
- Body parts
- Body colors
- Scales
- AccessoryBlob data (position, rotation, scale)

### `/avatar <username>` or `/avatar <user_id>`
Shows a Roblox user's current avatar with all equipped items.

**Example:** `/avatar Roblox` or `/avatar user_id:1`

### `/outfits <username>`
Lists all of a user's saved outfits with their IDs.

**Example:** `/outfits Roblox`

---

## Understanding Outfit IDs

### Roblox Official Outfit IDs
These are the IDs used by this bot. You can find them:
1. Go to a user's profile on roblox.com
2. Click on "Outfits"
3. The URL will show the outfit ID: `roblox.com/users/123/outfits?outfitId=456789`

### Catalog Avatar Creator Codes
The 6-character codes like "1560E9" used in Catalog Avatar Creator are **different** - they're internal to that game's database. This bot works with official Roblox outfit IDs.

---

## Troubleshooting

### "Could not find outfit with ID"
- Make sure you're using a valid Roblox outfit ID
- The outfit might be private or deleted

### "Commands not showing up"
- Wait a few minutes for Discord to sync commands
- Try running `/` in the chat to see available commands
- Make sure the bot has "applications.commands" scope

### "Missing Permissions"
- Make sure the bot has permission to send messages and embeds in the channel

---

## Hosting Options

### Free Hosting
- **Replit** - Free with some limitations
- **Railway** - Free tier available
- **Render** - Free tier with sleep after inactivity

### Paid Hosting
- **DigitalOcean** - $4-6/month droplets
- **Vultr** - Similar pricing
- **Your own computer** - Free but needs to stay on

---

## Project Structure

```
roblox_outfit_bot/
├── bot.py              # Main bot code
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

---

## API Endpoints Used

This bot uses official Roblox APIs:
- `avatar.roblox.com/v1/outfits/{id}/details` - Outfit details
- `avatar.roblox.com/v1/users/{id}/avatar` - User avatar
- `avatar.roblox.com/v1/users/{id}/outfits` - User's saved outfits
- `users.roblox.com/v1/usernames/users` - Username to ID conversion
- `thumbnails.roblox.com` - Avatar/outfit thumbnails

---

## Want Catalog Avatar Creator Support?

Catalog Avatar Creator uses its own internal database for the 6-character outfit codes. To support those, you'd need to either:
1. Reverse-engineer their API (likely against their ToS)
2. Contact the CAC developers for API access
3. Use a proxy that already has access (like Bloxiana does)

If you specifically need CAC support, let me know and I can help explore options!

---

## License

This project is for educational purposes. Use responsibly and follow Roblox's Terms of Service.
