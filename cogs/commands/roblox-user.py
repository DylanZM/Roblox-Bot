import discord
from discord.ext import commands
import requests
from discord import app_commands
import asyncio

class RobloxCog(commands.Cog):
    """Cog to get Roblox user information."""
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @staticmethod
    def _get_json(url: str, method: str = "get", payload: dict = None, timeout: int = 10):
        """Helper to make GET or POST requests and return JSON, or None on error."""
        try:
            if method == "get":
                resp = requests.get(url, timeout=timeout)
            else:
                resp = requests.post(url, json=payload, timeout=timeout)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"Request error to {url}: {e}")
            return None

    @staticmethod
    def _shorten(text: str, max_len: int = 100) -> str:
        """Shorten text to max_len characters, adding ... if needed."""
        return text if len(text) <= max_len else text[:max_len] + "..."

    @app_commands.command(name="roblox_user", description="Get full information about a Roblox user")
    async def get_roblox_user(self, interaction: discord.Interaction, username: str):
        """Slash command to get Roblox user information."""
        await interaction.response.defer()
        await asyncio.sleep(1)
        try:
            # Search user
            search_url = "https://users.roblox.com/v1/usernames/users"
            payload = {"usernames": [username], "excludeBannedUsers": True}
            data = self._get_json(search_url, method="post", payload=payload)
            if not data or not data.get('data'):
                return await interaction.followup.send("❌ User not found")
            user_info = data['data'][0]
            user_id = user_info['id']

            # Basic info
            user_url = f"https://users.roblox.com/v1/users/{user_id}"
            user_data = self._get_json(user_url)
            if not user_data:
                return await interaction.followup.send("❌ Could not get user info")

            # Presence
            presence_url = "https://presence.roblox.com/v1/presence/users"
            presence_payload = {"userIds": [user_id]}
            presence_data = self._get_json(presence_url, method="post", payload=presence_payload)
            status = "🔴 Offline"
            game_info = ""
            if presence_data and presence_data.get('userPresences'):
                user_presence = presence_data['userPresences'][0]
                user_status = user_presence.get('userPresenceType', 0)
                if user_status == 1:
                    status = "🟢 Online"
                elif user_status == 2:
                    status = "🎮 Playing"
                    game_id = user_presence.get('gameId')
                    if game_id:
                        game_url = f"https://games.roblox.com/v1/games/{game_id}"
                        game_data = self._get_json(game_url)
                        if game_data and game_data.get('data'):
                            game_name = game_data['data'][0].get('name', 'Unknown game')
                            game_info = f"\n🎯 **Playing:** [{game_name}](https://www.roblox.com/games/{game_id})"
                elif user_status == 3:
                    status = "🛠️ In Roblox Studio"

            # Main embed
            embed = discord.Embed(
                title=f"🎮 Info for {user_data['name']}",
                color=0x00A2FF,
                url=f"https://www.roblox.com/users/{user_id}/profile"
            )
            embed.add_field(name="🆔 ID", value=user_id, inline=True)
            embed.add_field(name="👤 Name", value=user_data['name'], inline=True)
            embed.add_field(name="📝 Display Name", value=user_data.get('displayName', 'N/A'), inline=True)
            embed.add_field(name="📅 Created", value=user_data.get('created', 'N/A')[:10], inline=True)
            embed.add_field(name="🔗 Status", value=f"{status}{game_info}", inline=True)

            # Friends, followers, following
            try:
                friends_count = self._get_json(f"https://friends.roblox.com/v1/users/{user_id}/friends/count").get('count', 'N/A')
                followers_count = self._get_json(f"https://friends.roblox.com/v1/users/{user_id}/followers/count").get('count', 'N/A')
                following_count = self._get_json(f"https://friends.roblox.com/v1/users/{user_id}/followings/count").get('count', 'N/A')
                embed.add_field(name="👥 Friends", value=f"{friends_count:,}" if friends_count != 'N/A' else 'N/A', inline=True)
                embed.add_field(name="👥 Followers", value=f"{followers_count:,}" if followers_count != 'N/A' else 'N/A', inline=True)
                embed.add_field(name="👥 Following", value=f"{following_count:,}" if following_count != 'N/A' else 'N/A', inline=True)
            except Exception as e:
                print(f"Error getting friends/followers: {e}")

            # Description
            description = self._shorten(user_data.get('description', 'No description') or 'No description')
            embed.add_field(name="📄 Description", value=description, inline=False)

            # Avatar and body
            avatar_data = self._get_json(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=420x420&format=Png&isCircular=false")
            if avatar_data and avatar_data.get('data'):
                embed.set_thumbnail(url=avatar_data['data'][0]['imageUrl'])
            await asyncio.sleep(1)
            body_data = self._get_json(f"https://thumbnails.roblox.com/v1/users/avatar?userIds={user_id}&size=420x420&format=Png&isCircular=false")
            if body_data and body_data.get('data'):
                embed.set_image(url=body_data['data'][0]['imageUrl'])

            embed.set_footer(text="Roblox Bot • Full user avatar", icon_url="https://www.roblox.com/favicon.ico")
            await interaction.followup.send(embed=embed)
        except Exception as e:
            await interaction.followup.send(f"❌ Error getting data: {str(e)}")

async def setup(bot: commands.Bot):
    """Setup to add the cog to the bot."""
    await bot.add_cog(RobloxCog(bot))
    
    
    