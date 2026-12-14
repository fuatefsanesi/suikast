import discord
from discord.ext import commands
import datetime

from config import OWNER_IDS, TIMEOUT_DURATION
from utils import send_log, log_embed, has_permission
from cogs.guard import warn_db


class Moderation(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    def cog_check(self, ctx: commands.Context) -> bool:
        """Tüm komutlar için yetki kontrolü."""
        return has_permission(ctx.author, OWNER_IDS)

    # ─── !warn ────────────────────────────────────────────────────────────────
    @commands.command(name="warn")
    async def warn(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Sebep belirtilmedi"):
        if member.bot:
            return await ctx.send("Botlara uyarı veremezsin.", delete_after=5)

        warn_db[ctx.guild.id][member.id] += 1
        warns = warn_db[ctx.guild.id][member.id]

        embed = log_embed(
            title="⚠️ Manuel Uyarı",
            color=discord.Color.yellow(),
            user=member,
            reason=reason,
            extra={"Toplam Uyarı": f"{warns}/5", "Yetkili": str(ctx.author)}
        )
        await ctx.send(f"{member.mention} uyarıldı. ({warns}/5)", delete_after=5)
        await send_log(self.bot, embed)

    # ─── !warns ───────────────────────────────────────────────────────────────
    @commands.command(name="warns")
    async def warns(self, ctx: commands.Context, member: discord.Member):
        count = warn_db[ctx.guild.id][member.id]
        await ctx.send(f"{member.mention} toplam **{count}/5** uyarısı var.", delete_after=10)

    # ─── !clearwarn ───────────────────────────────────────────────────────────
    @commands.command(name="clearwarn")
    async def clearwarn(self, ctx: commands.Context, member: discord.Member):
        warn_db[ctx.guild.id][member.id] = 0
        embed = log_embed(
            title="✅ Uyarı Sıfırlandı",
            color=discord.Color.green(),
            user=member,
            reason="Manuel sıfırlama",
            extra={"Yetkili": str(ctx.author)}
        )
        await ctx.send(f"{member.mention} uyarıları sıfırlandı.", delete_after=5)
        await send_log(self.bot, embed)

    # ─── !timeout ─────────────────────────────────────────────────────────────
    @commands.command(name="timeout")
    async def timeout_cmd(self, ctx: commands.Context, member: discord.Member, minutes: int = TIMEOUT_DURATION, *, reason: str = "Sebep belirtilmedi"):
        if member.bot:
            return await ctx.send("Botlara timeout veremezsin.", delete_after=5)
        duration = datetime.timedelta(minutes=minutes)
        try:
            await member.timeout(duration, reason=reason)
        except discord.Forbidden:
            return await ctx.send("Bu kullanıcıya timeout veremem (yetkim yok).", delete_after=5)

        embed = log_embed(
            title="🔇 Manuel Timeout",
            color=discord.Color.orange(),
            user=member,
            reason=reason,
            extra={"Süre": f"{minutes} dakika", "Yetkili": str(ctx.author)}
        )
        await ctx.send(f"{member.mention} {minutes} dakika susturuldu.", delete_after=5)
        await send_log(self.bot, embed)

    # ─── !untimeout ───────────────────────────────────────────────────────────
    @commands.command(name="untimeout")
    async def untimeout_cmd(self, ctx: commands.Context, member: discord.Member):
        try:
            await member.timeout(None)
        except discord.Forbidden:
            return await ctx.send("Bu kullanıcının timeout'unu kaldıramam.", delete_after=5)

        embed = log_embed(
            title="🔊 Timeout Kaldırıldı",
            color=discord.Color.green(),
            user=member,
            reason="Manuel kaldırma",
            extra={"Yetkili": str(ctx.author)}
        )
        await ctx.send(f"{member.mention} timeout kaldırıldı.", delete_after=5)
        await send_log(self.bot, embed)

    # ─── !kick ────────────────────────────────────────────────────────────────
    @commands.command(name="kick")
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Sebep belirtilmedi"):
        if member.bot:
            return await ctx.send("Botları atamazsın.", delete_after=5)
        try:
            await member.send(f"**{ctx.guild.name}** sunucusundan atıldınız.\nSebep: {reason}")
        except discord.Forbidden:
            pass
        try:
            await member.kick(reason=reason)
        except discord.Forbidden:
            return await ctx.send("Bu kullanıcıyı atamam (yetkim yok).", delete_after=5)

        embed = log_embed(
            title="👢 Kick",
            color=discord.Color.orange(),
            user=member,
            reason=reason,
            extra={"Yetkili": str(ctx.author)}
        )
        await ctx.send(f"{member.mention} sunucudan atıldı.", delete_after=5)
        await send_log(self.bot, embed)

    # ─── !ban ─────────────────────────────────────────────────────────────────
    @commands.command(name="ban")
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Sebep belirtilmedi"):
        if member.bot:
            return await ctx.send("Botları banlayamazsın.", delete_after=5)
        try:
            await member.send(f"**{ctx.guild.name}** sunucusundan banlandınız.\nSebep: {reason}")
        except discord.Forbidden:
            pass
        try:
            await member.ban(reason=reason, delete_message_days=0)
        except discord.Forbidden:
            return await ctx.send("Bu kullanıcıyı banlayamam (yetkim yok).", delete_after=5)

        embed = log_embed(
            title="🔨 Manuel Ban",
            color=discord.Color.red(),
            user=member,
            reason=reason,
            extra={"Yetkili": str(ctx.author)}
        )
        await ctx.send(f"{member.mention} banlandı.", delete_after=5)
        await send_log(self.bot, embed)

    # ─── !unban ───────────────────────────────────────────────────────────────
    @commands.command(name="unban")
    async def unban(self, ctx: commands.Context, user_id: int):
        try:
            user = await self.bot.fetch_user(user_id)
            await ctx.guild.unban(user)
        except discord.NotFound:
            return await ctx.send("Bu ID'ye sahip banlı kullanıcı bulunamadı.", delete_after=5)
        except discord.Forbidden:
            return await ctx.send("Unban yapamam (yetkim yok).", delete_after=5)

        embed = discord.Embed(
            title="✅ Unban",
            color=discord.Color.green(),
            description=f"{user} (`{user.id}`) unban edildi."
        )
        embed.add_field(name="Yetkili", value=str(ctx.author))
        await ctx.send(f"{user} unban edildi.", delete_after=5)
        await send_log(self.bot, embed)

    # ─── !sil / purge ─────────────────────────────────────────────────────────
    @commands.command(name="sil")
    async def sil(self, ctx: commands.Context, amount: int):
        if amount < 1 or amount > 100:
            return await ctx.send("1 ile 100 arası bir sayı gir.", delete_after=5)
        await ctx.channel.purge(limit=amount + 1)
        await ctx.send(f"{amount} mesaj silindi.", delete_after=4)

    # ─── !lock ────────────────────────────────────────────────────────────────
    @commands.command(name="lock")
    async def lock(self, ctx: commands.Context, channel: discord.TextChannel = None, *, reason: str = "Sebep belirtilmedi"):
        channel = channel or ctx.channel
        # @everyone rolünün send_messages iznini kapat
        overwrite = channel.overwrites_for(ctx.guild.default_role)
        overwrite.send_messages = False
        try:
            await channel.set_permissions(ctx.guild.default_role, overwrite=overwrite, reason=reason)
        except discord.Forbidden:
            return await ctx.send("Bu kanalı kilitleyemem (yetkim yok).", delete_after=5)

        await channel.send(f"🔒 Kanal kilitlendi. Sebep: {reason}")
        embed = discord.Embed(
            title="🔒 Kanal Kilitlendi",
            color=discord.Color.red(),
            timestamp=datetime.datetime.utcnow()
        )
        embed.add_field(name="Kanal", value=channel.mention, inline=True)
        embed.add_field(name="Yetkili", value=str(ctx.author), inline=True)
        embed.add_field(name="Sebep", value=reason, inline=False)
        await send_log(self.bot, embed)

    # ─── !unlock ──────────────────────────────────────────────────────────────
    @commands.command(name="unlock")
    async def unlock(self, ctx: commands.Context, channel: discord.TextChannel = None, *, reason: str = "Sebep belirtilmedi"):
        channel = channel or ctx.channel
        overwrite = channel.overwrites_for(ctx.guild.default_role)
        overwrite.send_messages = None  # None = varsayılana dön
        try:
            await channel.set_permissions(ctx.guild.default_role, overwrite=overwrite, reason=reason)
        except discord.Forbidden:
            return await ctx.send("Bu kanalın kilidini açamam (yetkim yok).", delete_after=5)

        await channel.send(f"🔓 Kanal kilidi açıldı. Sebep: {reason}")
        embed = discord.Embed(
            title="🔓 Kanal Kilidi Açıldı",
            color=discord.Color.green(),
            timestamp=datetime.datetime.utcnow()
        )
        embed.add_field(name="Kanal", value=channel.mention, inline=True)
        embed.add_field(name="Yetkili", value=str(ctx.author), inline=True)
        embed.add_field(name="Sebep", value=reason, inline=False)
        await send_log(self.bot, embed)

    # ─── Hata yakalama ────────────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_command_error(self, ctx: commands.Context, error):
        if isinstance(error, commands.CheckFailure):
            await ctx.send("Bu komutu kullanmaya yetkin yok.", delete_after=5)
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"Eksik argüman: `{error.param.name}`", delete_after=5)
        elif isinstance(error, commands.MemberNotFound):
            await ctx.send("Kullanıcı bulunamadı.", delete_after=5)
        elif isinstance(error, commands.BadArgument):
            await ctx.send("Geçersiz argüman.", delete_after=5)


async def setup(bot: commands.Bot):
    await bot.add_cog(Moderation(bot))
