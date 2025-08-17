import discord
from discord import app_commands
from discord.ext import commands
import requests

class RobloxCommands(commands.Cog):
    """Cog to open Roblox games by ID."""
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @staticmethod
    def _get_json(url: str, timeout: int = 10):
        """Helper to make GET requests and return JSON, or None on error."""
        try:
            resp = requests.get(url, timeout=timeout)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"Request error to {url}: {e}")
            return None

    @app_commands.command(
        name="play",
        description="Open a Roblox game by its ID"
    )
    @app_commands.describe(
        game_id="Game ID "
    )
    async def play(self, interaction: discord.Interaction, game_id: str):
        """Slash command to open a Roblox game by its ID."""
        await interaction.response.defer()
        try:
            if not game_id.isdigit():
                return await interaction.followup.send("❌ Please enter a valid ID (numbers only)")

            universe_url = f"https://apis.roblox.com/universes/v1/places/{game_id}/universe"
            universe_data = self._get_json(universe_url)
            if not universe_data or 'universeId' not in universe_data:
                return await self._send_simple_game_embed(interaction, game_id)

            universe_id = universe_data.get("universeId", game_id)
            game_info_url = f"https://games.roblox.com/v1/games?universeIds={universe_id}"
            game_data = self._get_json(game_info_url)

            game_name = f"Game ID: {game_id}"
            game_playing = 0
            game_visits = 0
            if game_data and game_data.get("data") and len(game_data["data"]) > 0:
                game_info = game_data["data"][0]
                game_name = game_info.get("name", game_name)
                game_playing = game_info.get("playing", 0)
                game_visits = game_info.get("visits", 0)

            thumbnail_url = f"https://thumbnails.roblox.com/v1/games/icons?universeIds={universe_id}&size=512x512&format=Png"
            thumbnail_data = self._get_json(thumbnail_url)
            thumbnail_image = None
            if thumbnail_data and thumbnail_data.get('data') and len(thumbnail_data['data']) > 0:
                thumbnail_image = thumbnail_data['data'][0]['imageUrl']

            embed = discord.Embed(
                title=f"🎮 {game_name}",
                url=f"https://www.roblox.com/games/{game_id}",
                color=0x00FF00,
                description=f"**Players:** {game_playing:,}\n**Visits:** {game_visits:,}" if game_playing > 0 else "Game found"
            )
            if thumbnail_image:
                embed.set_thumbnail(url=thumbnail_image)
            embed.add_field(name="🆔 Game ID", value=game_id, inline=True)
            embed.add_field(name="🔗 Link", value=f"[Play now](https://www.roblox.com/games/{game_id})", inline=False)
            embed.set_footer(text="Roblox Bot • Click the button to play", icon_url="https://www.roblox.com/favicon.ico")

            view = discord.ui.View()
            view.add_item(
                discord.ui.Button(
                    label="🎮 Play on Roblox",
                    url=f"https://www.roblox.com/games/{game_id}",
                    style=discord.ButtonStyle.url
                )
            )
            await interaction.followup.send(embed=embed, view=view)
        except Exception as e:
            await interaction.followup.send(f"❌ Error searching for the game: {str(e)}")

    async def _send_simple_game_embed(self, interaction: discord.Interaction, game_id: str):
        """Send a simple embed if no advanced game info is found."""
        embed = discord.Embed(
            title=f"🎮 Game ID: {game_id}",
            url=f"https://www.roblox.com/games/{game_id}",
            color=0x00FF00,
            description="Game found"
        )
        embed.add_field(name="🆔 Game ID", value=game_id, inline=True)
        embed.add_field(name="🔗 Link", value=f"[Play now](https://www.roblox.com/games/{game_id})", inline=False)
        embed.set_footer(text="Roblox Bot • Click the button to play", icon_url="https://www.roblox.com/favicon.ico")
        view = discord.ui.View()
        view.add_item(
            discord.ui.Button(
                label="🎮 Play on Roblox",
                url=f"https://www.roblox.com/games/{game_id}",
                style=discord.ButtonStyle.url
            )
        )
        await interaction.followup.send(embed=embed, view=view)

async def setup(bot: commands.Bot):
    """Setup to add the cog to the bot."""
    await bot.add_cog(RobloxCommands(bot))