import discord
from discord import app_commands
from discord.ext import commands
import requests


class RobloxItems(commands.Cog):
    """Cog to search Roblox items by ID."""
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

    @staticmethod
    def _shorten(text: str, max_len: int = 100) -> str:
        """Shorten text to max_len characters, adding ... if needed."""
        return text if len(text) <= max_len else text[:max_len] + "..."

    async def _fetch_item_data(self, item_id: str):
        """Try several APIs until data is found for the item."""
        data = self._get_json(f"https://economy.roblox.com/v2/assets/{item_id}/details")
        if data:
            return data
        data = self._get_json(f"https://catalog.roblox.com/v1/catalog/items/{item_id}/details")
        if data:
            return data
        asset_data = self._get_json(f"https://api.roblox.com/marketplace/productinfo?assetId={item_id}")
        if asset_data:
            return {
                'Name': asset_data.get('Name', 'Unnamed item'),
                'Description': asset_data.get('Description', 'No description'),
                'PriceInRobux': asset_data.get('PriceInRobux', 0),
                'AssetTypeId': asset_data.get('AssetTypeId', 0),
                'Creator': {
                    'Name': asset_data.get('Creator', 'Roblox'),
                    'Id': asset_data.get('CreatorTargetId', 1)
                },
                'IsForSale': asset_data.get('IsForSale', False),
                'IsLimited': asset_data.get('IsLimited', False),
                'IsLimitedUnique': asset_data.get('IsLimitedUnique', False),
                'Remaining': asset_data.get('Remaining', None)
            }
        return None

    @app_commands.command(name="roblox_item", description="Search a Roblox item by its ID")
    async def get_item(self, interaction: discord.Interaction, item_id: str):
        """Slash command to search a Roblox item by its ID."""
        await interaction.response.defer()
        try:
            if not item_id.isdigit():
                return await interaction.followup.send("❌ Please enter a valid ID (numbers only)")

            data = await self._fetch_item_data(item_id)
            if not data:
                return await interaction.followup.send("❌ Error searching for the item. Please try again later.")

            item_name = data.get('Name', 'Unnamed item')
            item_description = self._shorten(data.get('Description', 'No description'))
            item_price = data.get('PriceInRobux', 0)
            asset_type = data.get('AssetTypeId', 0)
            creator_name = data.get('Creator', {}).get('Name', 'Roblox')
            creator_id = data.get('Creator', {}).get('Id', 1)
            is_for_sale = data.get('IsForSale', False)
            is_limited = data.get('IsLimited', False)
            is_limited_unique = data.get('IsLimitedUnique', False)
            remaining = data.get('Remaining', None)

            thumbnail_data = self._get_json(f"https://thumbnails.roblox.com/v1/assets?assetIds={item_id}&size=420x420&format=Png")
            thumbnail_image = None
            if thumbnail_data and thumbnail_data.get('data') and len(thumbnail_data['data']) > 0:
                thumbnail_image = thumbnail_data['data'][0]['imageUrl']

            if is_limited or is_limited_unique:
                color = 0xFFD700
            elif is_for_sale:
                color = 0x00FF00
            else:
                color = 0xFF0000

            embed = discord.Embed(
                title=f"{item_name}",
                url=f"https://www.roblox.com/catalog/{item_id}",
                color=color,
                description=item_description
            )
            embed.add_field(name="🆔 ID", value=item_id, inline=True)
            embed.add_field(name="👤 Creator", value=f"[{creator_name}](https://www.roblox.com/users/{creator_id}/profile)", inline=True)

            if is_for_sale:
                price_text = "🆓 Free" if item_price == 0 else f"💰 {item_price:,} Robux"
            else:
                price_text = "❌ Not available"
            embed.add_field(name="💵 Price", value=price_text, inline=True)

            status_text = []
            if is_limited:
                status_text.append("🔥 Limited")
            if is_limited_unique:
                status_text.append("💎 Limited U")
            if is_for_sale:
                status_text.append("✅ For sale")
            else:
                status_text.append("❌ Not for sale")
            embed.add_field(name="📊 Status", value=" • ".join(status_text), inline=True)

            if (is_limited or is_limited_unique) and remaining is not None:
                embed.add_field(name="📈 Remaining", value=f"{remaining:,}", inline=True)

            if thumbnail_image:
                embed.set_thumbnail(url=thumbnail_image)

            embed.add_field(
                name="🔗 Links",
                value=f"[View on Roblox](https://www.roblox.com/catalog/{item_id}) • [Creator Profile](https://www.roblox.com/users/{creator_id}/profile)",
                inline=False
            )
            embed.set_footer(text="Roblox Bot • Item information", icon_url="https://www.roblox.com/favicon.ico")
            await interaction.followup.send(embed=embed)
        except Exception as e:
            await interaction.followup.send(f"❌ Error searching for the item: {str(e)}")

    @app_commands.command(name="roblox_shirt", description="Search a shirt by its ID")
    @app_commands.describe(shirt_id="ID of the shirt to search")
    async def get_shirt(self, interaction: discord.Interaction, shirt_id: str):
        """Specific command for shirts."""
        await self.get_item(interaction, shirt_id)

    @app_commands.command(name="roblox_pants", description="Search pants by their ID")
    @app_commands.describe(pants_id="ID of the pants to search")
    async def get_pants(self, interaction: discord.Interaction, pants_id: str):
        """Specific command for pants."""
        await self.get_item(interaction, pants_id)

    @app_commands.command(name="roblox_hat", description="Search a hat by its ID")
    @app_commands.describe(hat_id="ID of the hat to search")
    async def get_hat(self, interaction: discord.Interaction, hat_id: str):
        """Specific command for hats."""
        await self.get_item(interaction, hat_id)

async def setup(bot: commands.Bot):
    """Setup to add the cog to the bot."""
    await bot.add_cog(RobloxItems(bot))
async def setup(bot):
    await bot.add_cog(RobloxItems(bot))