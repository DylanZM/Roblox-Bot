import discord
from discord.ext import commands
from discord import app_commands
import datetime

class BanUser(commands.Cog):
    """Cog for banning and unbanning users in the server."""
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ban", description="Ban a user from the server")
    @app_commands.describe(
        usuario="User to ban",
        razon="Reason for the ban (optional)",
        eliminar_mensajes="Days of messages to delete (0-7, default 1)"
    )
    async def ban_user(self, interaction: discord.Interaction, usuario: discord.Member, razon: str = "Not specified", eliminar_mensajes: int = 1):
        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("❌ You do not have permission to ban users", ephemeral=True)
        if not interaction.guild.me.guild_permissions.ban_members:
            return await interaction.response.send_message("❌ I do not have permission to ban users", ephemeral=True)
        if usuario == interaction.user:
            return await interaction.response.send_message("❌ You cannot ban yourself", ephemeral=True)
        if usuario == self.bot.user:
            return await interaction.response.send_message("❌ You cannot ban the bot", ephemeral=True)
        if usuario.top_role >= interaction.user.top_role:
            return await interaction.response.send_message("❌ You cannot ban someone with a role equal to or higher than yours", ephemeral=True)
        if usuario.top_role >= interaction.guild.me.top_role:
            return await interaction.response.send_message("❌ I cannot ban someone with a role equal to or higher than mine", ephemeral=True)
        if eliminar_mensajes < 0 or eliminar_mensajes > 7:
            return await interaction.response.send_message("❌ The days of messages to delete must be between 0 and 7", ephemeral=True)
        try:
            try:
                embed_dm = discord.Embed(
                    title="🔨 You have been banned",
                    description=f"You have been banned from the server **{interaction.guild.name}**",
                    color=0xFF0000
                )
                embed_dm.add_field(name="📋 Reason", value=razon, inline=False)
                embed_dm.add_field(name="👤 Banned by", value=interaction.user.mention, inline=True)
                embed_dm.add_field(name="🕒 Date", value=f"<t:{int(datetime.datetime.now().timestamp())}:F>", inline=True)
                embed_dm.set_footer(text=f"Server: {interaction.guild.name}", icon_url=interaction.guild.icon.url if interaction.guild.icon else None)
                await usuario.send(embed=embed_dm)
                dm_sent = True
            except:
                dm_sent = False
            await usuario.ban(reason=f"Banned by {interaction.user} | Reason: {razon}", delete_message_days=eliminar_mensajes)
            embed = discord.Embed(
                title="🔨 User Banned",
                description=f"**{usuario.display_name}** has been banned from the server",
                color=0xFF0000
            )
            embed.add_field(name="👤 User", value=f"{usuario.mention} ({usuario.name}#{usuario.discriminator})", inline=True)
            embed.add_field(name="🆔 ID", value=usuario.id, inline=True)
            embed.add_field(name="📋 Reason", value=razon, inline=False)
            embed.add_field(name="🗑️ Messages deleted", value=f"{eliminar_mensajes} days", inline=True)
            embed.add_field(name="👮 Banned by", value=interaction.user.mention, inline=True)
            embed.add_field(name="📨 DM sent", value="✅ Yes" if dm_sent else "❌ No", inline=True)
            embed.add_field(name="🕒 Date", value=f"<t:{int(datetime.datetime.now().timestamp())}:F>", inline=False)
            embed.set_thumbnail(url=usuario.display_avatar.url)
            embed.set_footer(text=f"User ID: {usuario.id}", icon_url=interaction.user.display_avatar.url)
            await interaction.response.send_message(embed=embed)
        except discord.Forbidden:
            await interaction.response.send_message("❌ I do not have sufficient permissions to ban this user", ephemeral=True)
        except discord.HTTPException:
            await interaction.response.send_message("❌ Error banning the user. Try again", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"❌ Unexpected error: {str(e)}", ephemeral=True)

    @app_commands.command(name="unban", description="Unban a user from the server")
    @app_commands.describe(
        usuario_id="ID of the user to unban",
        razon="Reason for the unban (optional)"
    )
    async def unban_user(self, interaction: discord.Interaction, usuario_id: str, razon: str = "Not specified"):
        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("❌ You do not have permission to unban users", ephemeral=True)
        if not interaction.guild.me.guild_permissions.ban_members:
            return await interaction.response.send_message("❌ I do not have permission to unban users", ephemeral=True)
        if not usuario_id.isdigit():
            return await interaction.response.send_message("❌ Please provide a valid user ID", ephemeral=True)
        try:
            usuario = await self.bot.fetch_user(int(usuario_id))
            await interaction.guild.unban(usuario, reason=f"Unbanned by {interaction.user} | Reason: {razon}")
            embed = discord.Embed(
                title="✅ User Unbanned",
                description=f"**{usuario.display_name}** has been unbanned from the server",
                color=0x00FF00
            )
            embed.add_field(name="👤 User", value=f"{usuario.mention} ({usuario.name}#{usuario.discriminator})", inline=True)
            embed.add_field(name="🆔 ID", value=usuario.id, inline=True)
            embed.add_field(name="📋 Reason", value=razon, inline=False)
            embed.add_field(name="👮 Unbanned by", value=interaction.user.mention, inline=True)
            embed.add_field(name="🕒 Date", value=f"<t:{int(datetime.datetime.now().timestamp())}:F>", inline=True)
            embed.set_thumbnail(url=usuario.display_avatar.url)
            embed.set_footer(text=f"User ID: {usuario.id}", icon_url=interaction.user.display_avatar.url)
            await interaction.response.send_message(embed=embed)
        except discord.NotFound:
            await interaction.response.send_message("❌ The user is not banned or does not exist", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("❌ I do not have sufficient permissions to unban this user", ephemeral=True)
        except discord.HTTPException:
            await interaction.response.send_message("❌ Error unbanning the user. Try again", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"❌ Unexpected error: {str(e)}", ephemeral=True)

    @app_commands.command(name="banlist", description="Show the list of banned users")
    async def ban_list(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.ban_members:
            return await interaction.response.send_message("❌ You do not have permission to view the ban list", ephemeral=True)
        await interaction.response.defer()
        try:
            bans = [ban async for ban in interaction.guild.bans()]
            if not bans:
                embed = discord.Embed(
                    title="📋 Ban List",
                    description="There are no banned users in this server",
                    color=0x00FF00
                )
                return await interaction.followup.send(embed=embed)
            embed = discord.Embed(
                title="📋 Ban List",
                description=f"Total banned users: **{len(bans)}**",
                color=0xFF0000
            )
            for i, ban in enumerate(bans[:10]):
                user = ban.user
                reason = ban.reason or "Not specified"
                embed.add_field(
                    name=f"{i+1}. {user.name}#{user.discriminator}",
                    value=f"**ID:** {user.id}\n**Reason:** {reason}",
                    inline=False
                )
            if len(bans) > 10:
                embed.add_field(name="➕ More users", value=f"And {len(bans) - 10} more users...", inline=False)
            embed.set_footer(text=f"Page 1 of {(len(bans) // 10) + 1}", icon_url=interaction.guild.icon.url if interaction.guild.icon else None)
            await interaction.followup.send(embed=embed)
        except Exception as e:
            await interaction.followup.send(f"❌ Error getting the list: {str(e)}", ephemeral=True)

async def setup(bot):
    """Setup to add the cog to the bot."""
    await bot.add_cog(BanUser(bot))