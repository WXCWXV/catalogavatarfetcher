"""
Roblox Outfit Fetcher Discord Bot
A Discord bot that fetches outfit information from Roblox
"""

import discord
from discord import app_commands
import aiohttp
import json
from typing import Optional
import os

# Bot configuration - NO privileged intents needed!
intents = discord.Intents.default()
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

# Roblox API endpoints
ROBLOX_OUTFIT_DETAILS = "https://avatar.roblox.com/v1/outfits/{outfit_id}/details"
ROBLOX_USER_AVATAR = "https://avatar.roblox.com/v1/users/{user_id}/avatar"
ROBLOX_USER_OUTFITS = "https://avatar.roblox.com/v1/users/{user_id}/outfits?page=1&itemsPerPage=50"
ROBLOX_USER_LOOKUP = "https://users.roblox.com/v1/usernames/users"
ROBLOX_THUMBNAIL = "https://thumbnails.roblox.com/v1/users/avatar?userIds={user_id}&size=150x150&format=Png&isCircular=false"
ROBLOX_OUTFIT_THUMBNAIL = "https://thumbnails.roblox.com/v1/users/outfits?userOutfitIds={outfit_id}&size=150x150&format=Png&isCircular=false"

# Asset type mapping
ASSET_TYPE_NAMES = {
    2: "T-Shirt",
    8: "Hat",
    11: "Shirt",
    12: "Pants",
    17: "Head",
    18: "Face",
    27: "Torso",
    28: "Right Arm",
    29: "Left Arm",
    30: "Left Leg",
    31: "Right Leg",
    41: "Hair Accessory",
    42: "Face Accessory",
    43: "Neck Accessory",
    44: "Shoulder Accessory",
    45: "Front Accessory",
    46: "Back Accessory",
    47: "Waist Accessory",
    48: "Climb Animation",
    49: "Death Animation",
    50: "Fall Animation",
    51: "Idle Animation",
    52: "Jump Animation",
    53: "Run Animation",
    54: "Swim Animation",
    55: "Walk Animation",
    56: "Pose Animation",
    61: "Emote Animation",
    64: "Layered Clothing - Jacket",
    65: "Layered Clothing - Sweater",
    66: "Layered Clothing - Pants",
    67: "Layered Clothing - Shorts",
    68: "Layered Clothing - T-Shirt",
    69: "Layered Clothing - Shirt",
    70: "Layered Clothing - Dress/Skirt",
    71: "Layered Clothing - Left Shoe",
    72: "Layered Clothing - Right Shoe",
    76: "Dynamic Head",
    79: "Eyebrow Accessory",
    80: "Eyelash Accessory",
}


async def fetch_json(session: aiohttp.ClientSession, url: str) -> Optional[dict]:
    """Fetch JSON data from a URL."""
    try:
        async with session.get(url) as response:
            if response.status == 200:
                return await response.json()
            return None
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


async def get_user_id_from_username(session: aiohttp.ClientSession, username: str) -> Optional[int]:
    """Convert a Roblox username to user ID."""
    try:
        async with session.post(
            ROBLOX_USER_LOOKUP,
            json={"usernames": [username], "excludeBannedUsers": False},
            headers={"Content-Type": "application/json"}
        ) as response:
            if response.status == 200:
                data = await response.json()
                if data.get("data") and len(data["data"]) > 0:
                    return data["data"][0]["id"]
    except Exception as e:
        print(f"Error looking up username: {e}")
    return None


def categorize_assets(assets: list) -> dict:
    """Categorize assets by their type."""
    categories = {}
    
    for asset in assets:
        asset_type = asset.get("assetType", {})
        type_id = asset_type.get("id", 0)
        asset_id = asset.get("id", "Unknown")
        
        type_name = ASSET_TYPE_NAMES.get(type_id, f"Unknown Type ({type_id})")
        
        if type_name not in categories:
            categories[type_name] = []
        categories[type_name].append(asset_id)
    
    return categories


def create_outfit_embed(outfit_data: dict, thumbnail_url: str = None, title_override: str = None) -> discord.Embed:
    """Create a Discord embed from outfit data."""
    name = title_override or outfit_data.get("name", "Unknown Outfit")
    outfit_id = outfit_data.get("id", "Unknown")
    
    embed = discord.Embed(
        title=name,
        color=discord.Color.blue()
    )
    
    if thumbnail_url:
        embed.set_thumbnail(url=thumbnail_url)
    
    # Get assets
    assets = outfit_data.get("assets", [])
    categorized = categorize_assets(assets)
    
    # Add asset fields
    for category, ids in categorized.items():
        if ids:
            id_str = ", ".join(str(id) for id in ids)
            embed.add_field(
                name=f"**{category}**",
                value=id_str,
                inline=False
            )
    
    # Body colors
    body_colors = outfit_data.get("bodyColor3s", outfit_data.get("bodyColors", {}))
    if body_colors and isinstance(body_colors, dict):
        if "headColor3" in body_colors:
            color = body_colors["headColor3"]
            hex_color = f"#{int(color.get('r', 0)*255):02X}{int(color.get('g', 0)*255):02X}{int(color.get('b', 0)*255):02X}"
            embed.add_field(name="**Body Color**", value=hex_color, inline=False)
    
    # Scales
    scales = outfit_data.get("scale", {})
    if scales:
        scale_text = f"Height: {scales.get('height', 1.0)}, Width: {scales.get('width', 1.0)}, Head: {scales.get('head', 1.0)}"
        embed.add_field(name="**Scales**", value=scale_text, inline=False)
    
    embed.set_footer(text=f"ID: {outfit_id}")
    
    return embed


@bot.event
async def on_ready():
    """Called when the bot is ready."""
    print(f"✅ {bot.user} is now running!")
    try:
        synced = await tree.sync()
        print(f"✅ Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"❌ Error syncing commands: {e}")


@tree.command(name="outfit", description="Get outfit details from a Roblox outfit ID")
@app_commands.describe(outfit_id="The Roblox outfit ID to look up")
async def outfit_command(interaction: discord.Interaction, outfit_id: int):
    """Fetch and display outfit information."""
    await interaction.response.defer()
    
    async with aiohttp.ClientSession() as session:
        outfit_url = ROBLOX_OUTFIT_DETAILS.format(outfit_id=outfit_id)
        outfit_data = await fetch_json(session, outfit_url)
        
        if not outfit_data:
            await interaction.followup.send(
                embed=discord.Embed(
                    title="❌ Error",
                    description=f"Could not find outfit with ID: {outfit_id}",
                    color=discord.Color.red()
                )
            )
            return
        
        thumb_url = ROBLOX_OUTFIT_THUMBNAIL.format(outfit_id=outfit_id)
        thumb_data = await fetch_json(session, thumb_url)
        thumbnail = None
        if thumb_data and thumb_data.get("data"):
            thumbnail = thumb_data["data"][0].get("imageUrl")
        
        embed = create_outfit_embed(outfit_data, thumbnail)
        await interaction.followup.send(embed=embed)


@tree.command(name="avatar", description="Get a Roblox user's current avatar")
@app_commands.describe(username="The Roblox username to look up")
async def avatar_command(interaction: discord.Interaction, username: str):
    """Fetch and display a user's avatar information."""
    await interaction.response.defer()
    
    async with aiohttp.ClientSession() as session:
        user_id = await get_user_id_from_username(session, username)
        if not user_id:
            await interaction.followup.send(
                embed=discord.Embed(
                    title="❌ Error",
                    description=f"Could not find user: {username}",
                    color=discord.Color.red()
                )
            )
            return
        
        avatar_url = ROBLOX_USER_AVATAR.format(user_id=user_id)
        avatar_data = await fetch_json(session, avatar_url)
        
        if not avatar_data:
            await interaction.followup.send(
                embed=discord.Embed(
                    title="❌ Error",
                    description=f"Could not fetch avatar for: {username}",
                    color=discord.Color.red()
                )
            )
            return
        
        thumb_url = ROBLOX_THUMBNAIL.format(user_id=user_id)
        thumb_data = await fetch_json(session, thumb_url)
        thumbnail = None
        if thumb_data and thumb_data.get("data"):
            thumbnail = thumb_data["data"][0].get("imageUrl")
        
        avatar_data["id"] = user_id
        embed = create_outfit_embed(avatar_data, thumbnail, f"🎮 {username}'s Avatar")
        await interaction.followup.send(embed=embed)


@tree.command(name="outfits", description="List a Roblox user's saved outfits")
@app_commands.describe(username="The Roblox username to look up")
async def outfits_command(interaction: discord.Interaction, username: str):
    """List a user's saved outfits."""
    await interaction.response.defer()
    
    async with aiohttp.ClientSession() as session:
        user_id = await get_user_id_from_username(session, username)
        if not user_id:
            await interaction.followup.send(
                embed=discord.Embed(
                    title="❌ Error",
                    description=f"Could not find user: {username}",
                    color=discord.Color.red()
                )
            )
            return
        
        outfits_url = ROBLOX_USER_OUTFITS.format(user_id=user_id)
        outfits_data = await fetch_json(session, outfits_url)
        
        if not outfits_data or not outfits_data.get("data"):
            await interaction.followup.send(
                embed=discord.Embed(
                    title="📭 No Outfits Found",
                    description=f"This user has no public saved outfits.",
                    color=discord.Color.orange()
                )
            )
            return
        
        embed = discord.Embed(
            title=f"👕 {username}'s Saved Outfits",
            color=discord.Color.green()
        )
        
        outfit_list = []
        for outfit in outfits_data["data"][:25]:
            outfit_id = outfit.get("id")
            outfit_name = outfit.get("name", "Unnamed")
            outfit_list.append(f"**{outfit_name}** (ID: `{outfit_id}`)")
        
        embed.description = "\n".join(outfit_list)
        embed.set_footer(text=f"Use /outfit <id> to see details • Total: {len(outfits_data['data'])} outfits")
        
        await interaction.followup.send(embed=embed)


# Run the bot
if __name__ == "__main__":
    token = os.getenv("DISCORD_BOT_TOKEN")
    
    if not token:
        print("❌ Error: DISCORD_BOT_TOKEN environment variable not set!")
        print("\nTo run this bot:")
        print("1. Create a Discord application at https://discord.com/developers/applications")
        print("2. Create a bot and copy the token")
        print("3. Set the environment variable: export DISCORD_BOT_TOKEN='your_token_here'")
        print("4. Run this script again")
    else:
        bot.run(token)
